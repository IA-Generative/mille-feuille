"""Les mesures du jeu de référence (#762, #763) : leur lancement, ce que les workers y déposent, et ce qu'on en lit.

Seul ce que le modèle a trouvé est enregistré. Les comptes et les erreurs se calculent à la lecture, à partir des
résultats attendus de la version et de ces propositions : ce qui est supprimé avec un dossier sort des chiffres."""

import uuid
from collections import defaultdict
from collections.abc import Iterable
from dataclasses import dataclass, replace
from datetime import UTC, datetime
from types import SimpleNamespace

from sqlalchemy import func, select
from sqlalchemy.ext.asyncio import AsyncSession

from app import celery_client
from app.core.security.factory import RequestContext
from app.models.analyse import Analyse, LabelExample
from app.models.document_page import DocumentPage
from app.models.dossier import Dossier, DossierDocument
from app.models.reference_set import (
    ReferenceMeasure,
    ReferenceMeasureFailure,
    ReferenceMeasurePrediction,
    ReferenceSetPage,
    ReferenceSetResult,
    ReferenceSetVersion,
)
from app.models.token_usage import TokenUsage
from app.repositories.analyse_repository import AnalyseRepository
from app.repositories.dossier_repository import DossierRepository
from app.schemas.dossier import InternalDossierOut
from app.schemas.reference_set import (
    InternalMeasurePredictionIn,
    ReferenceErrorCountsOut,
    ReferenceErrorOut,
    ReferenceErrorsOut,
    ReferenceFieldObjectScoreOut,
    ReferenceGroupScoreOut,
    ReferenceMeasureOut,
    ReferenceObjectErrorOut,
    ReferenceObjectErrorsOut,
    ReferenceScoreOut,
)
from app.services import reference_compare, reference_objects, verification_coverage
from app.services.dossier_access import visible_clause
from app.services.internal_analyse import build_internal_analyse
from app.services.label_example_pages import ensure_pages

RUNNING, DONE, INCOMPLETE, STOPPED, FAILED = "en_cours", "terminée", "incomplète", "arrêtée", "échec"
# Les états dont les chiffres veulent dire quelque chose : chaque page a été traitée ou signalée en échec.
_MEASURED = (DONE, INCOMPLETE)
_GROUPS = {"label": "labels", "entity": "entities"}


class MeasureError(Exception):
    """La mesure demandée ne peut pas être lancée."""


class MeasureRunningError(MeasureError):
    pass


class DispatchError(MeasureError):
    pass


def stages_of(definitions: dict) -> list[str]:
    stages = ["classification"] if definitions["classification"]["labels"] else []
    return [*stages, "extraction"] if definitions["extraction"]["entities"] else stages


def _current(definitions: dict) -> dict:
    """Les définitions d'une mesure, sous la forme de `verification_coverage.current_definitions`."""
    return verification_coverage.current_definitions(
        [SimpleNamespace(**label) for label in definitions["classification"]["labels"]],
        [SimpleNamespace(**entity) for entity in definitions["extraction"]["entities"]],
        definitions["extraction"].get("groups"),
    )


@dataclass(frozen=True)
class _Found:
    """Une erreur à sa place."""

    page_id: uuid.UUID
    definition_id: str
    name: str
    error: reference_compare.Error
    # Face à une autre mesure : « new », « solved » ou « still ».
    status: str | None = None


@dataclass
class _Counted:
    scores: list[ReferenceScoreOut]
    errors: list[_Found]
    # Les (page, définition) mesurés.
    measured: set[tuple[uuid.UUID, str]]


class ReferenceMeasureRepository:
    def __init__(self, db: AsyncSession) -> None:
        self.db = db

    # --- Lancer et suivre ---

    async def version(self, analyse_id: uuid.UUID, number: int) -> ReferenceSetVersion | None:
        return await self.db.scalar(
            select(ReferenceSetVersion).where(
                ReferenceSetVersion.analyse_id == analyse_id, ReferenceSetVersion.number == number
            )
        )

    async def of_analyse(self, analyse_id: uuid.UUID, measure_id: uuid.UUID) -> ReferenceMeasure | None:
        return await self.db.scalar(
            select(ReferenceMeasure)
            .join(ReferenceSetVersion, ReferenceSetVersion.id == ReferenceMeasure.version_id)
            .where(ReferenceMeasure.id == measure_id, ReferenceSetVersion.analyse_id == analyse_id)
        )

    async def start(self, analyse_id: uuid.UUID, version: ReferenceSetVersion, user: RequestContext):
        """Mesure la version **en cours** de l'analyse sur cette version du jeu."""
        # Une seule mesure à la fois par analyse : vérifié sous le verrou de l'analyse.
        await self.db.execute(select(Analyse.id).where(Analyse.id == analyse_id).with_for_update())
        running = await self.db.scalar(
            select(ReferenceMeasure.id)
            .join(ReferenceSetVersion, ReferenceSetVersion.id == ReferenceMeasure.version_id)
            .where(ReferenceSetVersion.analyse_id == analyse_id, ReferenceMeasure.status == RUNNING)
        )
        if running is not None:
            raise MeasureRunningError("Une mesure de cette analyse est déjà en cours.")
        analyses = AnalyseRepository(self.db)
        analyse = await analyses.get(analyse_id)
        await ensure_pages(self.db, analyse)
        analyse = await analyses.get(analyse_id)
        definitions = build_internal_analyse(analyse).model_dump(mode="json", exclude={"agents"})
        stages = stages_of(definitions)
        pages = await self.db.scalar(
            select(func.count()).select_from(ReferenceSetPage).where(ReferenceSetPage.version_id == version.id)
        )
        if not stages or not pages:
            raise MeasureError("Il n'y a rien à mesurer : aucune page, ou ni classe ni entité.")
        measure = ReferenceMeasure(
            version_id=version.id,
            analyse_version=analyses.get_version_label(analyse),
            status=RUNNING,
            stage=stages[0],
            definitions=definitions,
            models=[],
            total=pages * len(stages),
            done=0,
            created_by=user.user_id,
            created_by_name=f"{user.first_name} {user.last_name}".strip() or None,
        )
        self.db.add(measure)
        await self.db.commit()
        await self._dispatch(measure)
        return measure

    async def _dispatch(self, measure: ReferenceMeasure) -> None:
        try:
            celery_client.dispatch_measure(str(measure.id), measure.stage)
        except Exception as error:
            await self._finish(measure, FAILED)
            raise DispatchError("La mesure n'a pas pu être lancée.") from error

    async def _finish(self, measure: ReferenceMeasure, status: str) -> None:
        measure.status, measure.finished_at = status, datetime.now(UTC)
        await self.db.commit()

    async def stop(self, measure: ReferenceMeasure) -> None:
        if measure.status == RUNNING:
            await self._finish(measure, STOPPED)

    # --- Ce que les workers lisent et déposent ---

    async def get(self, measure_id: uuid.UUID) -> ReferenceMeasure | None:
        return await self.db.get(ReferenceMeasure, measure_id)

    async def _page_ids(self, version_id: uuid.UUID) -> set[uuid.UUID]:
        return set(
            await self.db.scalars(
                select(ReferenceSetPage.document_page_id).where(ReferenceSetPage.version_id == version_id)
            )
        )

    async def input_dossiers(self, measure: ReferenceMeasure) -> list[dict]:
        """Les pages du jeu, rangées comme dans leurs dossiers : seules elles sont lues."""
        wanted = await self._page_ids(measure.version_id)
        dossier_ids = await self.db.scalars(
            select(DossierDocument.dossier_id)
            .join(DocumentPage, DocumentPage.dossier_document_id == DossierDocument.id)
            .where(DocumentPage.id.in_(wanted))
            .distinct()
        )
        dossiers = []
        for dossier_id in list(dossier_ids):
            dossier = await DossierRepository(self.db).get(dossier_id)
            body = InternalDossierOut.model_validate(dossier).model_dump(mode="json")
            documents = []
            for document in body["documents"]:
                pages = [page for page in document["pages"] if uuid.UUID(page["id"]) in wanted]
                if pages:
                    documents.append({**document, "pages": pages})
            dossiers.append({"id": body["id"], "documents": documents})
        return dossiers

    async def add_prediction(self, measure: ReferenceMeasure, body: InternalMeasurePredictionIn) -> None:
        """Une proposition par page du jeu qu'elle couvre ; hors de ces pages ou sans définition, elle ne compte pas."""
        if measure.status != RUNNING or body.definition_id is None:
            return
        wanted = await self._page_ids(measure.version_id)
        for page_id in {body.page_id, *body.page_ids} & wanted:
            self.db.add(
                ReferenceMeasurePrediction(
                    measure_id=measure.id,
                    document_page_id=page_id,
                    kind=body.kind,
                    definition_id=body.definition_id,
                    value=body.value,
                    source=body.source,
                    group_name=body.group_name,
                    group_object=body.group_object,
                    example_id=body.example_id,
                    example_page_number=body.example_page_number,
                )
            )
        await self.db.commit()

    async def page_labels(self, measure: ReferenceMeasure) -> tuple[dict, dict]:
        """Les labels trouvés **par cette mesure** et les exemples reconnus : ce sur quoi l'extraction limite ses
        recherches, à la place de la classification des dossiers."""
        rows = list(
            await self.db.scalars(
                select(ReferenceMeasurePrediction)
                .where(ReferenceMeasurePrediction.measure_id == measure.id, ReferenceMeasurePrediction.kind == "label")
                .order_by(ReferenceMeasurePrediction.created_at)
            )
        )
        labels: dict[uuid.UUID, set] = defaultdict(set)
        matches: dict[uuid.UUID, dict] = {}
        examples = {
            example.id: example
            for example in await self.db.scalars(
                select(LabelExample).where(LabelExample.id.in_([r.example_id for r in rows if r.example_id]))
            )
        }
        for row in rows:
            labels[row.document_page_id].add(row.definition_id)
            example = examples.get(row.example_id)
            number = row.example_page_number or 1
            if example is not None and number <= (example.page_count or 0):
                matches[row.document_page_id] = {
                    "example_id": str(example.id),
                    "page_number": number,
                    "key": example.page_key(number),
                }
        return {page: sorted(ids) for page, ids in labels.items()}, matches

    async def progress(
        self, measure: ReferenceMeasure, stage: str, page_ids: Iterable[uuid.UUID], *, failed: bool
    ) -> bool:
        """Compte les pages traitées. Rend vrai quand le worker doit s'arrêter."""
        if measure.status != RUNNING:
            return True
        found = set(page_ids) & await self._page_ids(measure.version_id)
        measure.done = min(measure.total, measure.done + len(found))
        kind = "label" if stage == "classification" else "entity"
        if failed:
            for page_id in found:
                self.db.add(ReferenceMeasureFailure(measure_id=measure.id, document_page_id=page_id, kind=kind))
        await self.db.commit()
        return False

    async def complete_stage(self, measure: ReferenceMeasure, stage: str, models: list[str], succeeded: bool) -> None:
        # Un message livré deux fois ne relance pas l'étape suivante.
        await self.db.refresh(measure, with_for_update=True)
        if measure.status != RUNNING or measure.stage != stage:
            await self.db.commit()
            return
        measure.models = sorted({*measure.models, *(m for m in models if m)})
        if not succeeded:
            await self._finish(measure, FAILED)
            return
        stages = stages_of(measure.definitions)
        following = stages[stages.index(stage) + 1 :]
        if following:
            measure.stage = following[0]
            await self.db.commit()
            await self._dispatch(measure)
            return
        failures = await self.db.scalar(
            select(func.count())
            .select_from(ReferenceMeasureFailure)
            .where(ReferenceMeasureFailure.measure_id == measure.id)
        )
        await self._finish(measure, INCOMPLETE if failures else DONE)

    # --- Ce qu'on en lit ---

    async def _count(self, measure: ReferenceMeasure) -> _Counted:
        coverage = dict(
            (
                await self.db.execute(
                    select(ReferenceSetPage.document_page_id, ReferenceSetPage.coverage).where(
                        ReferenceSetPage.version_id == measure.version_id
                    )
                )
            ).all()
        )
        expected: dict[tuple, list[str]] = defaultdict(list)
        rows = await self.db.execute(
            select(ReferenceSetPage.document_page_id, ReferenceSetResult)
            .join(ReferenceSetResult, ReferenceSetResult.page_id == ReferenceSetPage.id)
            .where(ReferenceSetPage.version_id == measure.version_id)
        )
        for page_id, result in rows:
            expected[(page_id, str(result.definition_id))].append(result.value)
        found: dict[tuple, list[str]] = defaultdict(list)
        for prediction in await self.db.scalars(
            select(ReferenceMeasurePrediction).where(ReferenceMeasurePrediction.measure_id == measure.id)
        ):
            found[(prediction.document_page_id, str(prediction.definition_id))].append(prediction.value)
        failed = set(
            (
                await self.db.execute(
                    select(ReferenceMeasureFailure.document_page_id, ReferenceMeasureFailure.kind).where(
                        ReferenceMeasureFailure.measure_id == measure.id
                    )
                )
            ).all()
        )

        current = _current(measure.definitions)
        types = {str(e["id"]): e["type"] for e in measure.definitions["extraction"]["entities"]}
        scores, errors, measured = [], [], set()
        for kind, group in _GROUPS.items():
            for definition_id, (name, revision) in current[group].items():
                # Une page ne mesure que ce pour quoi elle a été vérifiée, même si la définition a changé depuis.
                pages = [
                    page_id
                    for page_id, covered in coverage.items()
                    if definition_id in covered.get(group, {}) and (page_id, kind) not in failed
                ]
                right = extra = missed = 0
                for page_id in pages:
                    place = (page_id, definition_id)
                    wanted, got = expected.get(place, []), found.get(place, [])
                    if kind == "label":
                        # Une classe est trouvée ou non : sa valeur est son nom, qui peut avoir changé.
                        wanted, got = [name] if wanted else [], [name] if got else []
                    outcome = reference_compare.compare(
                        f"{page_id}\x1f{definition_id}", types.get(definition_id), wanted, got, pair=kind == "entity"
                    )
                    right, extra, missed = right + outcome.right, extra + outcome.extra, missed + outcome.missed
                    errors += [_Found(page_id, definition_id, name, error) for error in outcome.errors]
                    measured.add(place)
                scores.append(
                    ReferenceScoreOut(
                        id=definition_id,
                        kind="classification" if kind == "label" else "entity",
                        name=name,
                        revision=revision,
                        covered=bool(pages),
                        right=right,
                        extra=extra,
                        missed=missed,
                    )
                )
        return _Counted(scores, errors, measured)

    async def _objects(self, measure: ReferenceMeasure) -> tuple[bool, list[tuple[str, reference_objects.GroupResult]]]:
        """La mesure par objet de chaque groupe, et si la version du jeu le permet. Les pages comptent pour un champ
        comme dans le reste de la mesure : vérifiées pour lui, et sans échec."""
        definitions = measure.definitions["extraction"]
        groups = definitions.get("groups") or []
        if not groups:
            return True, []
        version = await self.db.get(ReferenceSetVersion, measure.version_id)
        if not version.has_objects:
            return False, []
        entities = {str(e["id"]): e for e in definitions["entities"]}
        rows = await self.db.execute(
            select(
                ReferenceSetPage.document_page_id,
                ReferenceSetPage.coverage,
                DocumentPage.dossier_document_id,
                DocumentPage.page_number,
            )
            .join(DocumentPage, DocumentPage.id == ReferenceSetPage.document_page_id)
            .where(ReferenceSetPage.version_id == measure.version_id)
        )
        failed = set(
            await self.db.scalars(
                select(ReferenceMeasureFailure.document_page_id).where(
                    ReferenceMeasureFailure.measure_id == measure.id, ReferenceMeasureFailure.kind == "entity"
                )
            )
        )
        pages = {
            page_id: (str(document_id), number, coverage.get("entities", {}))
            for page_id, coverage, document_id, number in rows
            if page_id not in failed
        }
        expected = await self.db.execute(
            select(ReferenceSetPage.document_page_id, ReferenceSetResult)
            .join(ReferenceSetResult, ReferenceSetResult.page_id == ReferenceSetPage.id)
            .where(ReferenceSetPage.version_id == measure.version_id, ReferenceSetResult.group_object.is_not(None))
        )
        found = await self.db.scalars(
            select(ReferenceMeasurePrediction).where(
                ReferenceMeasurePrediction.measure_id == measure.id,
                ReferenceMeasurePrediction.group_object.is_not(None),
            )
        )

        def values(items) -> dict[str, list[reference_objects.Value]]:
            by_group: dict = defaultdict(list)
            for page_id, item in items:
                entity = entities.get(str(item.definition_id))
                page = pages.get(page_id)
                if entity is None or page is None or str(item.definition_id) not in page[2]:
                    continue
                # La page sert à ouvrir l'erreur et à ordonner : son identifiant après son numéro.
                where = f"{page[1]:06d}:{page_id}"
                by_group[entity.get("group")].append(
                    reference_objects.Value(page[0], item.group_object, entity["name"], item.value, where)
                )
            return by_group

        wanted = values(expected.all())
        got = values((prediction.document_page_id, prediction) for prediction in found)
        results = []
        for group in groups:
            members = [e for e in definitions["entities"] if e.get("group") == group["name"]]
            results.append(
                (
                    group["name"],
                    reference_objects.measure_group(
                        wanted.get(group["name"], []),
                        got.get(group["name"], []),
                        fields=[e["name"] for e in members],
                        keys={e["name"] for e in members if e.get("identifies")},
                        single=group.get("cardinality") == "unique",
                        types={e["name"]: e["type"] for e in members},
                    ),
                )
            )
        return True, results

    async def object_errors(
        self,
        measure: ReferenceMeasure,
        user: RequestContext,
        *,
        group: str,
        error_type: str | None,
        page: int,
        page_size: int,
    ) -> ReferenceObjectErrorsOut:
        """Les erreurs d'un groupe ; seules celles des dossiers visibles de la personne sont montrées."""
        results = dict((await self._objects(measure))[1]) if measure.status in _MEASURED else {}
        errors = results[group].errors if group in results else []
        page_ids = {uuid.UUID(error.page.split(":", 1)[1]) for error in errors}
        rows = await self.db.execute(
            select(DocumentPage.id, DocumentPage.page_number, DossierDocument.name, DossierDocument.id, Dossier.id)
            .join(DossierDocument, DossierDocument.id == DocumentPage.dossier_document_id)
            .join(Dossier, Dossier.id == DossierDocument.dossier_id)
            .where(DocumentPage.id.in_(page_ids), visible_clause(user))
        )
        places = {row[0]: row[1:] for row in rows}
        shown = [(e, places[pid]) for e in errors if (pid := uuid.UUID(e.page.split(":", 1)[1])) in places]
        hidden = len(errors) - len(shown)
        if error_type:
            shown = [item for item in shown if item[0].type == error_type]
        shown.sort(key=lambda item: (item[1][1], str(item[1][2]), item[0].object, item[0].field or ""))
        return ReferenceObjectErrorsOut(
            items=[
                ReferenceObjectErrorOut(
                    type=error.type,
                    object=error.object,
                    field=error.field,
                    expected=error.expected,
                    found=error.found,
                    page=number,
                    document_name=name,
                    document_id=document_id,
                    dossier_id=dossier_id,
                )
                for error, (number, name, document_id, dossier_id) in shown[(page - 1) * page_size : page * page_size]
            ],
            total=len(shown),
            hidden=hidden,
        )

    async def out(self, measure: ReferenceMeasure) -> ReferenceMeasureOut:
        failed = await self.db.scalar(
            select(func.count(ReferenceMeasureFailure.document_page_id.distinct())).where(
                ReferenceMeasureFailure.measure_id == measure.id
            )
        )
        tokens = (
            await self.db.execute(
                select(
                    func.coalesce(func.sum(TokenUsage.input_tokens), 0),
                    func.coalesce(func.sum(TokenUsage.output_tokens), 0),
                ).where(TokenUsage.measure_id == measure.id)
            )
        ).one()
        available, objects = await self._objects(measure) if measure.status in _MEASURED else (True, [])
        return ReferenceMeasureOut(
            objects_available=available,
            groups=[
                ReferenceGroupScoreOut(
                    name=name,
                    expected=result.expected,
                    found=result.found,
                    missed=result.missed,
                    extra=result.extra,
                    errors=len(result.errors),
                    fields=[
                        ReferenceFieldObjectScoreOut(name=f, right=c[0], misplaced=c[1], extra=c[2], missed=c[3])
                        for f, c in result.fields.items()
                    ],
                )
                for name, result in objects
            ],
            id=measure.id,
            analyse_version=measure.analyse_version,
            status=measure.status,
            models=measure.models,
            created_at=measure.created_at,
            created_by_name=measure.created_by_name,
            finished_at=measure.finished_at,
            total=measure.total,
            done=measure.done,
            failed_pages=failed,
            input_tokens=tokens[0],
            output_tokens=tokens[1],
            scores=(await self._count(measure)).scores if measure.status in _MEASURED else [],
        )

    async def of_version(self, version: ReferenceSetVersion) -> list[ReferenceMeasureOut]:
        """La plus récente d'abord."""
        measures = await self.db.scalars(
            select(ReferenceMeasure)
            .where(ReferenceMeasure.version_id == version.id)
            .order_by(ReferenceMeasure.created_at.desc())
        )
        return [await self.out(measure) for measure in list(measures)]

    async def errors(
        self,
        measure: ReferenceMeasure,
        user: RequestContext,
        *,
        against: ReferenceMeasure | None,
        error_type: str | None,
        page: int,
        page_size: int,
    ) -> ReferenceErrorsOut:
        empty = _Counted([], [], set())
        counted = await self._count(measure) if measure.status in _MEASURED else empty
        entries = counted.errors
        if against is not None:
            earlier = await self._count(against) if against.status in _MEASURED else empty
            # On ne compare que ce que les deux mesures ont mesuré, page par page.
            both = counted.measured & earlier.measured
            now = [e for e in counted.errors if (e.page_id, e.definition_id) in both]
            before = [e for e in earlier.errors if (e.page_id, e.definition_id) in both]
            old_ids, new_ids = {e.error.id for e in before}, {e.error.id for e in now}
            entries = [replace(e, status="still" if e.error.id in old_ids else "new") for e in now]
            entries += [replace(e, status="solved") for e in before if e.error.id not in new_ids]

        places = {}
        rows = await self.db.execute(
            select(DocumentPage.id, DocumentPage.page_number, DossierDocument.name, DossierDocument.id, Dossier.id)
            .join(DossierDocument, DossierDocument.id == DocumentPage.dossier_document_id)
            .join(Dossier, Dossier.id == DossierDocument.dossier_id)
            .where(DocumentPage.id.in_({entry.page_id for entry in entries}), visible_clause(user))
        )
        for page_id, number, document_name, document_id, dossier_id in rows:
            places[page_id] = (document_name, number, document_id, dossier_id)
        shown = [entry for entry in entries if entry.page_id in places]
        hidden = len(entries) - len(shown)
        counts = None
        if against is not None:
            counts = ReferenceErrorCountsOut(
                **{s: sum(e.status == s for e in entries) for s in ("new", "solved", "still")}
            )
        if error_type:
            shown = [entry for entry in shown if entry.error.type == error_type]
        order = {"new": 0, "solved": 1, "still": 2, None: 0}
        shown.sort(key=lambda e: (order[e.status], places[e.page_id], e.name, e.error.id))
        return ReferenceErrorsOut(
            items=[
                ReferenceErrorOut(
                    id=entry.error.id,
                    type=entry.error.type,
                    name=entry.name,
                    expected=entry.error.expected,
                    found=entry.error.found,
                    dossier_id=places[entry.page_id][3],
                    document_id=places[entry.page_id][2],
                    document_name=places[entry.page_id][0],
                    page=places[entry.page_id][1],
                    status=entry.status,
                )
                for entry in shown[(page - 1) * page_size : page * page_size]
            ],
            total=len(shown),
            hidden=hidden,
            counts=counts,
        )
