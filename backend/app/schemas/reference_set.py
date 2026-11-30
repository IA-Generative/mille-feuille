from datetime import datetime

from pydantic import BaseModel


class ReferenceSetVersionOut(BaseModel):
    number: int
    created_at: datetime
    created_by: str
    created_by_name: str | None
    # Ce qu'il en reste : les pages d'un dossier supprimé depuis n'y sont plus.
    pages: int
    dossiers: int


class ReferenceSetAsideOut(BaseModel):
    """Les pages vérifiées qu'une nouvelle version ne prendrait pas, et pourquoi."""

    # Un résultat y attend une décision.
    pending: int
    # L'analyse du dossier n'a pas fini sa classification ou son extraction.
    unfinished: int
    # La vérification ne couvre aucune des classes et entités en cours.
    outdated: int


class ReferenceSetPreviewOut(BaseModel):
    pages: int
    dossiers: int
    set_aside: ReferenceSetAsideOut
