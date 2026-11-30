from __future__ import annotations

import builtins
import uuid
from typing import TYPE_CHECKING

from millefeuille.models import (
    Analyse,
    AnalyseCreate,
    AnalyseListItem,
    Page,
    ReferenceSetPreview,
    ReferenceSetVersion,
)

if TYPE_CHECKING:
    from millefeuille._http import HTTPClient


class AnalysesResource:
    """Ressource `/api/analyses` (analyses persistantes)."""

    def __init__(self, http: HTTPClient) -> None:
        self._http = http

    def list(self, page: int = 1, page_size: int = 20, q: str | None = None) -> Page[AnalyseListItem]:
        """Liste paginée ; `q` filtre par nom (insensible à la casse)."""
        data = self._http.get_json("/analyses", params={"page": page, "page_size": page_size, "q": q})
        return Page[AnalyseListItem].model_validate(data)

    def get(self, analyse_id: uuid.UUID | str) -> Analyse:
        """Définition complète : classification, extraction, agents."""
        return Analyse.model_validate(self._http.get_json(f"/analyses/{analyse_id}"))

    def create(self, name: str, description: str) -> Analyse:
        """Crée une analyse (nom + description, tous deux obligatoires côté serveur)."""
        body = AnalyseCreate(name=name, description=description)
        response = self._http.request("POST", "/analyses", json=body.model_dump(mode="json", exclude_none=True))
        return Analyse.model_validate(response.json())

    def delete(self, analyse_id: uuid.UUID | str) -> None:
        self._http.request("DELETE", f"/analyses/{analyse_id}")

    def reference_set_versions(self, analyse_id: uuid.UUID | str) -> builtins.list[ReferenceSetVersion]:
        """Versions figées du jeu de référence, la plus récente d'abord (droit de configurer l'analyse)."""
        data = self._http.get_json(f"/analyses/{analyse_id}/reference-set/versions")
        return [ReferenceSetVersion.model_validate(item) for item in data]

    def preview_reference_set(self, analyse_id: uuid.UUID | str) -> ReferenceSetPreview:
        """Ce qu'une nouvelle version prendrait aujourd'hui."""
        return ReferenceSetPreview.model_validate(self._http.get_json(f"/analyses/{analyse_id}/reference-set/preview"))

    def freeze_reference_set(self, analyse_id: uuid.UUID | str) -> ReferenceSetVersion:
        """Fige une nouvelle version avec les pages vérifiées en entier."""
        response = self._http.request("POST", f"/analyses/{analyse_id}/reference-set/versions")
        return ReferenceSetVersion.model_validate(response.json())
