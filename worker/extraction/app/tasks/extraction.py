"""Tâche d'extraction d'entités nommées.

Stratégie : regrouper les pages par batch (EXTRACTION_BATCH_SIZE, défaut 5)
pour optimiser le contexte et le coût. Pour chaque batch :
1. Envoyer le texte de toutes les pages au LLM avec les définitions
   d'entités et le prompt d'extraction.
2. Le LLM renvoie un structured output (ExtractionResult) listant les
   entités trouvées, avec pour chacune les numéros de pages où elle
   apparaît.
3. Déposer chaque entité comme une prédiction (kind=ENTITY) sur la
   première page où elle apparaît, en référençant toutes les pages
   concernées via page_ids.

Une entité qui s'étend sur plusieurs pages n'est déposée qu'une fois (sur
la première page), avec page_ids pointant vers toutes les pages où elle
apparaît - cohérent avec le modèle DocumentPrediction qui supporte les
entités multi-pages.
"""

import logging
import time
from functools import partial

from app import api_client, asked, entity_agent, groups, llm, measure, nature, rag, scope, usage, zone_location
from app.celery_app import celery_app
from app.config import settings
from app.extraction_planner import group_definitions, new_entities, normalize_value, plan_lots, text_budget
from app.fingerprint import extraction_fingerprint, group_extraction_fingerprint, rag_extraction_fingerprint
from app.locate import find_spans, rects_for_span

logger = logging.getLogger(__name__)

_STATUS_TERMINE = "terminé"
_STATUS_ECHEC = "échec"


def _find_step_id(dossier: dict, kind: str) -> str | None:
    for step in dossier.get("execution_steps", []):
        if step["kind"] == kind:
            return step["id"]
    return None


def _collect_pages(dossier: dict) -> tuple[list[dict], dict[int, str]]:
    """Collecte toutes les pages de tous les documents. Renvoie la liste des
    pages (avec page_number, content, id) et un mapping page_number -> id."""
    all_pages: list[dict] = []
    page_id_by_number: dict[int, str] = {}
    for document in dossier["documents"]:
        for page in document["pages"]:
            page_number = page["page_number"]
            all_pages.append(
                {
                    "page_number": page_number,
                    "content": page.get("content") or "",
                    "id": page["id"],
                }
            )
            page_id_by_number[page_number] = page["id"]
    return all_pages, page_id_by_number


def _bounding_box_ids(
    client, page_id: str, spans: list[tuple[int, int]], text_boxes_by_page: dict[str, list[dict]]
) -> list[str]:
    """Crée les bbox des spans sur la page et renvoie leurs ids. Un complément de la prédiction : une page sans texte
    positionné (extraite avant cette fonctionnalité) ou une erreur ne fait jamais échouer l'extraction."""
    # Une mesure ne compare pas les zones : rien à dessiner sur la page.
    if not spans or measure.current():
        return []
    try:
        if page_id not in text_boxes_by_page:
            text_boxes_by_page[page_id] = api_client.get_text_boxes(client, page_id)
        ids = []
        for span_start, span_end in spans:
            for rect in rects_for_span(text_boxes_by_page[page_id], span_start, span_end):
                ids.append(api_client.add_bounding_box(client, page_id, **rect)["id"])
        return ids
    except Exception:
        logger.warning("Could not locate an entity on page %s", page_id, exc_info=True)
        return []


def _located_passages(
    entity_value, content_by_number: dict[int, str], page_id_by_number: dict, batch_page_numbers: set
) -> list[dict]:
    """Les passages cités par le LLM, retrouvés dans le texte de leur page : (page, texte brut de la page, intervalle
    de caractères). Un passage hors du lot, de page inconnue ou introuvable est écarté ; un passage qui apparaît
    plusieurs fois dans la page prend la première occurrence. Les doublons sont retirés."""
    located: list[dict] = []
    seen: set[tuple[int, int, int]] = set()
    for passage in entity_value.passages:
        number = passage.page_number
        content = content_by_number.get(number, "")
        if number not in batch_page_numbers or number not in page_id_by_number:
            continue
        spans = find_spans(content, passage.text, limit=1)
        if not spans or (number, *spans[0]) in seen:
            continue
        start, end = spans[0]
        seen.add((number, start, end))
        located.append(
            {
                "page_number": number,
                "document_page_id": page_id_by_number[number],
                "text": content[start:end],
                "char_start": start,
                "char_end": end,
            }
        )
    return located


def _deposit_entity(
    client,
    entity_value,
    entity_def_by_name: dict,
    page_id_by_number: dict,
    batch_page_numbers: set,
    unit_id: str | None = None,
    content_by_number: dict[int, str] | None = None,
    text_boxes_by_page: dict[str, list[dict]] | None = None,
    group_name: str | None = None,
    group_object: int | None = None,
    review_reason: str | None = None,
    source: str = "textual",
) -> bool:
    """Dépose une entité extraite comme prédiction. Renvoie True si le dépôt
    a réussi, False si l'entité n'est pas dans les définitions."""
    entity_def = entity_def_by_name.get(entity_value.entity_name)
    if entity_def is None:
        logger.warning("Entity '%s' not in definitions, skipping", entity_value.entity_name)
        return False

    entity_page_numbers = [pn for pn in entity_value.page_numbers if pn in batch_page_numbers]
    if not entity_page_numbers:
        entity_page_numbers = [min(batch_page_numbers)]

    first_page_id = page_id_by_number[entity_page_numbers[0]]
    all_page_ids = [page_id_by_number[pn] for pn in entity_page_numbers]

    contents = content_by_number or {}
    boxes_cache = text_boxes_by_page if text_boxes_by_page is not None else {}
    # Le LLM ne donne pas d'offsets : on retrouve dans la page le passage brut qu'il cite. Ce que l'on stocke est le
    # texte de la page à cet endroit (pas la copie du LLM, qui peut différer d'un espace ou d'une casse).
    passages = _located_passages(entity_value, contents, page_id_by_number, batch_page_numbers)
    bounding_box_ids = []
    if passages:
        entity_page_numbers = sorted({p["page_number"] for p in passages})
        first_page_id = page_id_by_number[entity_page_numbers[0]]
        all_page_ids = [page_id_by_number[pn] for pn in entity_page_numbers]
        for passage in passages:
            span = [(passage["char_start"], passage["char_end"])]
            bounding_box_ids += _bounding_box_ids(client, passage["document_page_id"], span, boxes_cache)
    else:
        # Aucun passage localisable : on cherche la valeur elle-même, comme avant.
        for page_number in entity_page_numbers:
            spans = find_spans(contents.get(page_number, ""), entity_value.value)
            bounding_box_ids += _bounding_box_ids(client, page_id_by_number[page_number], spans, boxes_cache)

    api_client.add_prediction(
        client,
        first_page_id,
        kind="entity",
        name=entity_value.entity_name,
        value=entity_value.value,
        confidence=entity_value.confidence,
        entity_definition_id=entity_def["id"],
        page_ids=all_page_ids,
        bounding_box_ids=bounding_box_ids,
        unit_id=unit_id,
        passages=[{k: v for k, v in p.items() if k != "page_number"} for p in passages],
        group_name=group_name,
        group_object=group_object,
        review_reason=review_reason,
        source=source,
    )
    logger.info(
        "Entity '%s' = '%s' (confidence=%.2f, pages=%s)",
        entity_value.entity_name,
        entity_value.value,
        entity_value.confidence,
        entity_page_numbers,
    )
    return True


def _process_batch(
    client,
    batch: list[dict],
    entity_defs: list[dict],
    entity_def_by_name: dict,
    extraction_prompt: str,
    page_id_by_number: dict,
    unit_id: str | None = None,
    seen: set[tuple[str, str]] | None = None,
    source: dict | None = None,
) -> int:
    """Traite un batch de pages : extraction LLM + dépôt des entités. ``source`` : d'où vient le document.
    Renvoie le nombre d'entités déposées. ``seen`` (mode par document) écarte
    les entités déjà extraites par un lot précédent du même document et du
    même groupe de définitions (recouvrement entre lots)."""
    batch_page_numbers = {p["page_number"] for p in batch}

    result = llm.extract_entities_batch(
        pages=[{"page_number": p["page_number"], "content": p["content"]} for p in batch],
        entity_definitions=entity_defs,
        extraction_prompt=extraction_prompt,
        source=source,
    )

    entities = [e for e in result.entities if e.entity_name in entity_def_by_name]
    if seen is not None:
        entities = new_entities(entities, seen)

    content_by_number = {p["page_number"]: p["content"] for p in batch}
    text_boxes_by_page: dict[str, list[dict]] = {}
    count = 0
    for entity_value in entities:
        if _deposit_entity(
            client,
            entity_value,
            entity_def_by_name,
            page_id_by_number,
            batch_page_numbers,
            unit_id,
            content_by_number,
            text_boxes_by_page,
        ):
            count += 1
    return count


def _page_dicts(document: dict) -> tuple[list[dict], dict[int, str]]:
    """Pages d'un document (page_number, content, id) et mapping page_number -> id.
    Les numéros de page sont propres à chaque document : le mapping aussi."""
    pages = [
        {"page_number": page["page_number"], "content": page.get("content") or "", "id": page["id"]}
        for page in document.get("pages", [])
    ]
    return pages, {page["page_number"]: page["id"] for page in pages}


def _run_unit(
    client,
    dossier_id: str,
    description: dict,
    fingerprint: str,
    work,
    on_reused=None,
) -> int:
    """Déclare une unité, exécute le travail, la marque terminée ou en échec
    (l'erreur remonte comme avant). Une unité **reprise** de l'analyse précédente
    (même empreinte, #119) n'est pas calculée : ses éléments sont déjà copiés."""
    unit = api_client.declare_unit(client, dossier_id, "extraction", description, fingerprint=fingerprint)
    if unit is not None and unit.reused:
        if on_reused is not None:
            on_reused(unit.entities)
        return 0
    unit_id = unit.id if unit else None
    try:
        count = work(unit_id)
    except Exception:
        api_client.complete_unit(client, unit_id, _STATUS_ECHEC)
        raise
    api_client.complete_unit(client, unit_id, _STATUS_TERMINE)
    return count


def _seed_seen(seen: set[tuple[str, str]], entities: list[tuple[str, str]]) -> None:
    """Une unité reprise n'est pas recalculée : ses entités amorcent la fusion des
    doublons pour les lots suivants du même document et du même groupe."""
    seen.update((name, normalize_value(value)) for name, value in entities)


def _extract_legacy(
    client,
    dossier_id: str,
    all_pages: list[dict],
    page_id_by_number: dict,
    entity_defs: list[dict],
    extraction_prompt: str,
) -> int:
    """Ancien découpage (EXTRACTION_MODE=legacy) : lots de EXTRACTION_BATCH_SIZE
    pages sur tout le dossier, toutes les définitions dans un seul appel. Une
    unité par lot, avec son empreinte."""
    entity_def_by_name = {entity["name"]: entity for entity in entity_defs}
    batch_size = settings.EXTRACTION_BATCH_SIZE
    total = 0
    for i in range(0, len(all_pages), batch_size):
        batch = all_pages[i : i + batch_size]
        total += _run_unit(
            client,
            dossier_id,
            {"page_numbers": [p["page_number"] for p in batch], "page_ids": [p["id"] for p in batch]},
            extraction_fingerprint(batch, entity_defs, extraction_prompt),
            lambda unit_id, batch=batch: _process_batch(
                client, batch, entity_defs, entity_def_by_name, extraction_prompt, page_id_by_number, unit_id
            ),
        )
    return total


def _extract_by_document(
    client, dossier_id: str, dossier: dict, entity_defs: list[dict], extraction_prompt: str
) -> int:
    """Découpage par document (issue #126) : pour chaque document, chaque groupe
    de définitions et chaque lot de pages (défini par un budget de jetons, avec
    recouvrement), un appel au LLM = une unité de calcul avec son empreinte.
    Aucun lot ne chevauche deux documents."""
    groups = group_definitions(entity_defs, settings.EXTRACTION_DEFINITIONS_PER_GROUP)
    total = 0
    for document in dossier["documents"]:
        pages, page_id_by_number = _page_dicts(document)
        if not pages:
            continue
        source = document.get("source")
        for group_index, group in enumerate(groups):
            group_by_name = {entity["name"]: entity for entity in group}
            budget = text_budget(
                max_tokens=settings.EXTRACTION_MAX_TOKENS,
                reserved_output_tokens=settings.EXTRACTION_RESERVED_OUTPUT_TOKENS,
                prompt=extraction_prompt + llm.source_section(source),
                definitions=group,
            )
            seen: set[tuple[str, str]] = set()
            for lot in plan_lots(pages, budget=budget, overlap=settings.EXTRACTION_OVERLAP_PAGES):
                total += _run_unit(
                    client,
                    dossier_id,
                    {
                        "document_id": document["id"],
                        "page_numbers": [p["page_number"] for p in lot],
                        "page_ids": [p["id"] for p in lot],
                        "group": group_index,
                        "definition_ids": [entity["id"] for entity in group],
                    },
                    extraction_fingerprint(lot, group, extraction_prompt, source),
                    partial(
                        _process_batch,
                        client,
                        lot,
                        group,
                        group_by_name,
                        extraction_prompt,
                        page_id_by_number,
                        seen=seen,
                        source=source,
                    ),
                    on_reused=partial(_seed_seen, seen),
                )
    return total


def _process_group_document(
    client,
    document: dict,
    group: dict,
    members: list[dict],
    extraction_prompt: str,
    step_id: str | None,
    unit_id: str | None,
) -> int:
    """Les objets d'un groupe dans un document : un appel par lot de pages, fusion des objets, puis une prédiction par
    valeur avec le numéro de son objet. Renvoie le nombre de valeurs déposées."""
    pages, page_id_by_number = _page_dicts(document)
    source = document.get("source")
    budget = text_budget(
        max_tokens=settings.EXTRACTION_MAX_TOKENS,
        reserved_output_tokens=settings.EXTRACTION_RESERVED_OUTPUT_TOKENS,
        prompt=extraction_prompt + (group.get("instructions") or "") + llm.source_section(source),
        definitions=members,
    )
    lots = []
    for lot in plan_lots(pages, budget=budget, overlap=settings.EXTRACTION_OVERLAP_PAGES):
        found = llm.extract_group_batch(
            pages=[{"page_number": p["page_number"], "content": p["content"]} for p in lot],
            group=group,
            entity_definitions=members,
            extraction_prompt=extraction_prompt,
            source=source,
        )
        numbers = [p["page_number"] for p in lot]
        # Une page hors du lot ne peut pas avoir été lue ; sans page, la valeur est rattachée au début du lot.
        for item in found:
            for values in item.values():
                for value in values:
                    value.page_numbers = [n for n in value.page_numbers if n in numbers] or numbers[:1]
        lots.append(found)

    keys = [d["name"] for d in members if d.get("identifies")]
    objects, seen_in = groups.merge_tracked(lots, group.get("cardinality"), keys)
    doubtful = groups.doubts(objects, seen_in, members) if group.get("cardinality") != groups.UNIQUE else {}
    single = {d["name"] for d in members if not d.get("multiple")}
    by_name = {d["name"]: d for d in members}
    contents = {p["page_number"]: p["content"] for p in pages}
    boxes: dict[str, list[dict]] = {}
    count = 0
    for number, item in enumerate(objects, 1):
        for name, values in item.items():
            reason = _review_reason(group["name"], name in single and len(values) > 1, doubtful.get(number))
            for value in values:
                count += _deposit_entity(
                    client,
                    llm.EntityValue(
                        entity_name=name,
                        value=value.value,
                        confidence=value.confidence,
                        page_numbers=value.page_numbers,
                        passages=value.passages,
                    ),
                    by_name,
                    page_id_by_number,
                    set(page_id_by_number),
                    unit_id,
                    contents,
                    boxes,
                    group_name=group["name"],
                    group_object=number,
                    review_reason=reason,
                )
    short = str(document["id"])[:8]
    api_client.journal(client, step_id, f"Document {short}, {group['name']} : {len(objects)} objet(s)")
    different = groups.conflicts(objects, members)
    if different:
        api_client.journal(
            client,
            step_id,
            f"Document {short}, {group['name']} : plusieurs valeurs différentes à vérifier pour {', '.join(different)}",
            "warning",
        )
    if doubtful:
        numbers = ", ".join(str(number) for number in sorted(doubtful))
        api_client.journal(
            client,
            step_id,
            f"Document {short}, {group['name']} : objets {numbers} peut-être en double, à vérifier",
            "warning",
        )
    return count


def _review_reason(group: str, several: bool, same: list[int] | None) -> str | None:
    """Pourquoi une valeur d'un objet est à revoir, None si rien ne la rend douteuse."""
    if several:
        return "Plusieurs valeurs différentes pour ce champ."
    if same:
        others = ", ".join(f"{group} {number}" for number in same[:3])
        return f"Peut-être le même objet que {others}."
    return None


def _extract_group(
    client,
    dossier_id: str,
    dossier: dict,
    group: dict,
    members: list[dict],
    extraction_prompt: str,
    found: set[tuple[str, str]],
    step_id: str | None,
) -> int:
    """Un groupe dans chaque document, une unité de calcul par document (la fusion porte sur tout le document).
    ``found`` retient les documents où il a été trouvé : leur reste n'est pas lu pour lui."""
    total = 0
    for document in dossier["documents"]:
        key = (group["name"], document["id"])
        pages, _ = _page_dicts(document)
        if not pages or key in found:
            continue

        def reused(entities, key=key):
            if entities:
                found.add(key)

        count = _run_unit(
            client,
            dossier_id,
            {"document_id": document["id"], "page_ids": [p["id"] for p in pages], "group_name": group["name"]},
            group_extraction_fingerprint(pages, group, members, extraction_prompt, document.get("source")),
            partial(_process_group_document, client, document, group, members, extraction_prompt, step_id),
            on_reused=reused,
        )
        if count:
            found.add(key)
        total += count
    return total


def _extract_semantic(
    client,
    dossier_id: str,
    dossier: dict,
    all_pages: list[dict],
    page_id_by_number: dict,
    entity_defs: list[dict],
    extraction_prompt: str,
    declared_groups: list[dict] | None = None,
    found: set[tuple[str, str]] | None = None,
    step_id: str | None = None,
    rag_on: bool = False,
) -> int:
    """Extraction sémantique (LLM, source=textual) : les définitions de nature sémantique, et les entités que
    l'agent RAG
    ne traite pas (booléens, ou RAG désactivé). Les définitions d'un groupe sont extraites par objet. Renvoie le
    nombre de valeurs déposées."""
    semantic_defs, grouped = groups.split(nature.semantic(entity_defs, rag_on), declared_groups or [])
    found = set() if found is None else found
    total = sum(
        _extract_group(client, dossier_id, dossier, group, members, extraction_prompt, found, step_id)
        for group, members in grouped
    )
    if not semantic_defs:
        return total
    if settings.EXTRACTION_MODE == "legacy":
        return total + _extract_legacy(
            client, dossier_id, all_pages, page_id_by_number, semantic_defs, extraction_prompt
        )
    return total + _extract_by_document(client, dossier_id, dossier, semantic_defs, extraction_prompt)


def _process_rag_document(
    client,
    dossier_id: str,
    pages: list[dict],
    page_id_by_number: dict,
    entity_defs: list[dict],
    extraction_prompt: str,
    source: dict | None,
    step_id: str | None,
    document_id: str,
    unit_id: str | None,
) -> int:
    """Extrait les entités d'un document avec l'agent RAG et les dépose (source=rag), chacune sur la première page où
    elle apparaît et en référençant toutes ses pages. Renvoie le nombre d'entités déposées. Chaque étape de l'agent est
    journalisée (logs du worker et journal de l'étape : `info` et `debug`)."""
    label = f"Document {str(document_id)[:8]} (recherche)"

    def log(level: str, message: str) -> None:
        logger.log(logging.DEBUG if level == "debug" else logging.INFO, "%s : %s", label, message)
        api_client.journal(client, step_id, f"{label} : {message}", level)

    started = time.monotonic()
    index = rag.DossierIndex(client, dossier_id, pages)
    log("info", f"Recherche {index.mode} dans l'index du dossier, {index.page_count} page(s) dans la portée")
    result = entity_agent.extract(index, entity_defs, extraction_prompt, source, log)
    by_name = {entity["name"]: entity for entity in entity_defs}
    entities = [e for e in result.entities if e.entity_name in by_name]
    # Une même valeur citée deux fois par l'agent n'est déposée qu'une fois.
    entities = new_entities(entities, set())
    page_numbers = {page["page_number"] for page in pages}
    content_by_number = {page["page_number"]: page["content"] for page in pages}
    text_boxes_by_page: dict[str, list[dict]] = {}
    ignored = len(result.entities) - len(entities)
    if ignored:
        log("warning", f"{ignored} entité(s) ignorée(s) : nom absent des définitions")
    deposited = sum(
        _deposit_entity(
            client,
            entity,
            by_name,
            page_id_by_number,
            page_numbers,
            unit_id,
            content_by_number,
            text_boxes_by_page,
            source="rag",
        )
        for entity in entities
    )
    log("info", f"{deposited} entité(s) déposée(s) en {time.monotonic() - started:.1f} s")
    return deposited


def _extract_with_rag(
    client,
    dossier_id: str,
    dossier: dict,
    entity_defs: list[dict],
    extraction_prompt: str,
    step_id: str | None = None,
    index_fingerprint: str | None = None,
) -> tuple[int, int]:
    """Extraction par l'agent RAG de chaque document, une unité de calcul par document (avec son empreinte). Un échec
    sur un document est journalisé et ne fait pas échouer l'étape. Renvoie (entités déposées, documents en échec)."""
    defs = nature.supported(entity_defs)
    if not defs:
        return 0, 0
    total = failed = 0
    documents = [document for document in dossier["documents"] if document.get("pages")]
    for position, document in enumerate(documents, start=1):
        pages, page_id_by_number = _page_dicts(document)
        if not pages:
            continue
        api_client.journal(
            client,
            step_id,
            f"Progression : recherche dans le document {position}/{len(documents)} "
            f"({str(document['id'])[:8]}, {len(pages)} page(s))",
        )
        source = document.get("source")
        try:
            total += _run_unit(
                client,
                dossier_id,
                {"document_id": document["id"], "page_ids": [p["id"] for p in pages], "source": "rag"},
                rag_extraction_fingerprint(pages, defs, extraction_prompt, source, index_fingerprint),
                partial(
                    _process_rag_document,
                    client,
                    dossier_id,
                    pages,
                    page_id_by_number,
                    defs,
                    extraction_prompt,
                    source,
                    step_id,
                    document["id"],
                ),
            )
        except Exception as error:
            if measure.current():
                raise
            logger.warning("RAG extraction failed for document %s", document["id"], exc_info=True)
            api_client.journal(
                client,
                step_id,
                f"Document {str(document['id'])[:8]} : extraction par recherche en échec, "
                f"{type(error).__name__} : {error}",
                "warning",
            )
            failed += 1
    return total, failed


# Le flux éphémère dépose l'extraction de texte et cette tâche en même temps : les pages n'existent qu'une fois
# l'extraction terminée. On se replanifie tant qu'un document est en attente/en cours, sinon on conclurait sur 0 page.
_EXTRACTION_PENDING = {"en_attente", "en_cours"}
_PAGES_RETRY_DELAY_SECONDS = 5
_PAGES_MAX_RETRIES = 120


def _text_extraction_pending(dossier: dict) -> bool:
    return any(document.get("text_extraction_status") in _EXTRACTION_PENDING for document in dossier["documents"])


# Une entité limitée à des labels attend que la classification ait fini : les pages du label ne sont connues qu'alors.
# Les deux étapes tournent sur des files différentes, l'attente ne bloque donc pas la classification. Une classification
# en échec n'est pas attendue : les pages non classées n'appartiennent à aucun label.
_CLASSIFICATION_PENDING = {"en_attente", "en_cours"}
_CLASSIFICATION_MAX_RETRIES = 720  # une heure, à 5 s d'écart


def _classification_pending(dossier: dict) -> bool:
    return any(
        step["kind"] == "classification" and step.get("status") in _CLASSIFICATION_PENDING
        for step in dossier.get("execution_steps", [])
    )


def _extract_scoped(
    client,
    dossier_id: str,
    dossier: dict,
    entity_defs: list[dict],
    extraction_prompt: str,
    step_id: str | None = None,
    declared_groups: list[dict] | None = None,
    rag_on: bool = False,
    index_fingerprint: str | None = None,
) -> tuple[int, int, int, list[str]]:
    """Extrait chaque groupe de définitions de même portée (label, zones) dans le dossier tel que ce groupe le voit.
    Renvoie (entités du LLM, entités de l'agent RAG, pages lues, remarques pour le journal)."""
    page_labels: dict[str, list[str]] = {}
    matches: dict[str, dict] = {}
    if scope.has_label_scope(entity_defs) or scope.has_zone_scope(entity_defs):
        page_labels, matches = api_client.get_page_classification(client, dossier_id)
    llm_total = rag_total = pages_read = 0
    notes: list[str] = []
    asked_rows: list[dict] = []
    # Les (groupe, document) déjà trouvés là où ils étaient attendus.
    found_groups: set[tuple[str, str]] = set()
    locate = zone_location.memoized(zone_location.locate_zones)
    partitions = list(scope.partition(entity_defs))
    for position, (key, defs) in enumerate(partitions, start=1):
        names = ", ".join(d["name"] for d in defs)
        api_client.journal(
            client, step_id, f"Progression : groupe de définitions {position}/{len(partitions)} ({names})"
        )
        # Une définition sans portée lit tout le dossier. Les autres le lisent en deux fois : là où la valeur est
        # attendue, puis tout le reste, pour dire où elle a été trouvée.
        passes: list[tuple[bool | None, dict]] = [(None, dossier)]
        if key != scope.UNSCOPED:
            view, kept, unreadable = scope.scoped_dossier(client, dossier, key, page_labels, matches, locate)
            if unreadable:
                notes.append(f"{names} : {unreadable} page(s) sans texte positionné, zone non appliquée")
            if kept == 0:
                notes.append(f"{names} : aucune page là où c'était demandé, cherché dans le reste du dossier")
            other, _ = scope.elsewhere_dossier(client, dossier, key, page_labels, matches, locate)
            for row in scope.asked_zones(dossier, key, page_labels, matches, locate):
                asked_rows += [{**row, "definition_id": d["id"], "definition_name": d["name"]} for d in defs]
            passes = [(True, view), (False, other)]
        group_pages: set[str] = set()
        elsewhere = 0
        for in_scope, view in passes:
            all_pages, page_id_by_number = _collect_pages(view)
            if not all_pages:
                continue
            group_pages.update(page["id"] for page in all_pages)
            where = {True: " (là où c'est demandé)", False: " (reste du dossier)", None: ""}[in_scope]
            api_client.journal(client, step_id, f"{names}{where} : lecture de {len(all_pages)} page(s)")
            with asked.searching(in_scope):
                started = time.monotonic()
                semantic = _extract_semantic(
                    client,
                    dossier_id,
                    view,
                    all_pages,
                    page_id_by_number,
                    defs,
                    extraction_prompt,
                    declared_groups,
                    found_groups,
                    step_id,
                    rag_on,
                )
                llm_total += semantic
                elsewhere += semantic if in_scope is False else 0
                api_client.journal(
                    client,
                    step_id,
                    f"{names}{where} : {semantic} entité(s) par l'IA en {time.monotonic() - started:.1f} s",
                )
                if rag_on:
                    started = time.monotonic()
                    found, failed = _extract_with_rag(
                        client, dossier_id, view, defs, extraction_prompt, step_id, index_fingerprint
                    )
                    rag_total += found
                    elsewhere += found if in_scope is False else 0
                    api_client.journal(
                        client,
                        step_id,
                        f"{names}{where} : {found} entité(s) par l'extraction par recherche "
                        f"en {time.monotonic() - started:.1f} s",
                    )
                    if failed:
                        notes.append(f"{names} : extraction par recherche en échec sur {failed} document(s)")
        pages_read = max(pages_read, len(group_pages))
        if elsewhere:
            notes.append(f"{names} : {elsewhere} valeur(s) trouvée(s) hors de l'endroit demandé")
    api_client.replace_asked_zones(client, dossier_id, asked_rows)
    return llm_total, rag_total, pages_read, notes


def _rag_state(task, client, dossier_id: str, analyse_id: str) -> tuple[bool, str | None, str | None]:
    """L'extraction par recherche peut-elle tourner : (oui/non, empreinte des réglages de l'index, remarque pour le
    journal). Elle lit l'index de recherche du dossier : on attend qu'il contienne toutes les pages (relance toutes les
    5 s, `RAG_INDEX_MAX_WAIT_RETRIES` au plus). Sans index (réglages de recherche incomplets), index jamais prêt ou
    backend injoignable, ces entités reviennent à l'extraction par l'IA : elles ne restent pas sans extraction."""
    if not settings.RAG_ENABLED:
        return False, None, None
    entities = api_client.get_analyse_definitions(client, analyse_id)["extraction"]["entities"]
    if not nature.supported(entities):
        return False, None, None
    try:
        state = api_client.get_search_readiness(client, dossier_id)
    except Exception:
        logger.warning("État de l'index de recherche indisponible pour le dossier %s", dossier_id, exc_info=True)
        return False, None, "Index de recherche injoignable : entités simples extraites par l'IA"
    if not state["available"]:
        return False, None, "Pas d'index de recherche (réglages de l'analyse incomplets) : entités simples par l'IA"
    if state["ready"]:
        return True, state.get("fingerprint"), None
    if task.request.retries < settings.RAG_INDEX_MAX_WAIT_RETRIES:
        raise task.retry(countdown=_PAGES_RETRY_DELAY_SECONDS, max_retries=None)
    return False, None, f"Index de recherche pas prêt ({state['pending_pages']} page(s) en attente) : entités par l'IA"


@celery_app.task(name="app.tasks.extract_dossier_entities", bind=True)
def extract_dossier_entities(self, dossier_id: str) -> None:
    usage.bind("extract_dossier_entities", dossier_id=dossier_id)
    with api_client.get_client() as client:
        dossier = api_client.get_dossier(client, dossier_id)
        if _text_extraction_pending(dossier):
            raise self.retry(countdown=_PAGES_RETRY_DELAY_SECONDS, max_retries=_PAGES_MAX_RETRIES)
        analyse_id = dossier["analyse_id"]
        if _classification_pending(dossier) and scope.needs_classification(
            api_client.get_analyse_definitions(client, analyse_id)["extraction"]["entities"]
        ):
            raise self.retry(countdown=_PAGES_RETRY_DELAY_SECONDS, max_retries=_CLASSIFICATION_MAX_RETRIES)
        rag_on, index_fingerprint, rag_note = _rag_state(self, client, dossier_id, analyse_id)

        step_id = _find_step_id(dossier, "extraction")
        if step_id:
            api_client.add_execution_log(client, step_id, message="Extraction d'entités démarrée")

        try:
            definitions = api_client.get_analyse_definitions(client, analyse_id)
            entity_defs = definitions["extraction"]["entities"]
            extraction_prompt = definitions["extraction"]["prompt"]
            simple = ", et extraction par recherche" if rag_on else ""
            api_client.journal(
                client,
                step_id,
                f"{len(entity_defs)} entité(s) définie(s). Modèle : {settings.LLM_MODEL}{simple}",
            )
            if rag_note:
                api_client.journal(client, step_id, rag_note, "warning")

            if not entity_defs:
                logger.warning(
                    "No entity definitions for analyse %s, skipping extraction",
                    analyse_id,
                )
                if step_id:
                    api_client.complete_execution_step(
                        client,
                        step_id,
                        status=_STATUS_TERMINE,
                        output="Aucune entité définie",
                    )
                return

            all_pages, _ = _collect_pages(dossier)

            if not all_pages:
                if step_id:
                    api_client.complete_execution_step(
                        client,
                        step_id,
                        status=_STATUS_TERMINE,
                        output="Aucune page à traiter",
                    )
                return

            # Deux extractions de même niveau : les entités nommées vont à l'agent RAG, le reste (sémantique) au
            # LLM. Les
            # définitions sont groupées par portée : tout le dossier, ou les pages d'un label (et leurs zones).
            llm_entities, rag_entities, pages_read, notes = _extract_scoped(
                client,
                dossier_id,
                dossier,
                entity_defs,
                extraction_prompt,
                step_id,
                definitions["extraction"].get("groups", []),
                rag_on,
                index_fingerprint,
            )
            for note in notes:
                api_client.journal(client, step_id, note, "warning")

            output = f"{llm_entities} entité(s) extraite(s) par l'IA sur {pages_read} page(s)"
            if rag_on:
                output += f", {rag_entities} par l'extraction par recherche"
            if notes:
                output += " — " + " ; ".join(notes)
            if step_id:
                api_client.complete_execution_step(client, step_id, status=_STATUS_TERMINE, output=output)
            logger.info("Extraction complete for dossier %s: %s", dossier_id, output)

        except Exception as error:
            logger.exception("Extraction failed for dossier %s", dossier_id)
            if step_id:
                api_client.add_execution_log(client, step_id, level="error", message=str(error))
                api_client.complete_execution_step(client, step_id, status=_STATUS_ECHEC, output=str(error))
            raise


@celery_app.task(name="app.tasks.measure_extraction")
def measure_extraction(measure_id: str) -> None:
    """Extrait les entités des pages d'une version du jeu de référence (#763), document par document : un document en
    échec est signalé et les suivants continuent."""
    with api_client.get_client() as client, measure.running(measure_id):
        given = measure.read_input(client)
        if given["stopped"]:
            return
        try:
            extraction = given["definitions"]["extraction"]
            for dossier in given["dossiers"]:
                usage.bind("measure_extraction", dossier_id=dossier["id"], measure_id=measure_id)
                for document in dossier["documents"]:
                    failed = False
                    try:
                        _extract_scoped(
                            client,
                            dossier["id"],
                            {**dossier, "documents": [document]},
                            extraction["entities"],
                            extraction["prompt"],
                            declared_groups=extraction.get("groups", []),
                        )
                    except Exception:
                        logger.warning("Mesure %s : document %s en échec", measure_id, document["id"], exc_info=True)
                        failed = True
                    page_ids = [page["id"] for page in document["pages"]]
                    if measure.progress(client, "extraction", page_ids, failed=failed):
                        return
        except Exception:
            measure.complete(client, "extraction", [], succeeded=False)
            raise
        measure.complete(client, "extraction", [settings.LLM_MODEL])
