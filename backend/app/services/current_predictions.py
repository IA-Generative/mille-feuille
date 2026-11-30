"""Quelles prédictions comptent encore ?

Une relance ne supprime pas les prédictions des exécutions précédentes : leurs pages les gardent, et l'historique de
l'analyse de dossier s'y réfère. Compte une prédiction que **l'analyse courante** reprend (version retenue ou dernière
version du modèle d'un de ses éléments), ou qu'aucune analyse ne connaît (dossier sans analyse, dépôt hors unité). Ne
compte plus celle qu'une analyse précédente connaît et que la courante n'a pas reprise.
"""

from sqlalchemy import ColumnElement, exists, func, not_, or_, select
from sqlalchemy.orm import aliased

from app.models.document_page import DocumentPrediction
from app.models.dossier_analysis import AnalysisElement, AnalysisElementVersion, DossierAnalysis


def current_prediction_clause() -> ColumnElement[bool]:
    """Condition SQL sur `DocumentPrediction`, pour un `where` comme pour `relationship.and_(...)`."""
    version, element, analysis = (
        aliased(AnalysisElementVersion),
        aliased(AnalysisElement),
        aliased(DossierAnalysis),
    )
    other = aliased(DossierAnalysis)
    known = (
        select(1)
        .select_from(version)
        .join(element, element.id == version.element_id)
        .join(analysis, analysis.id == element.analysis_id)
        .where(
            version.prediction_id == DocumentPrediction.id,
            or_(version.id == element.retained_version_id, version.id == element.latest_model_version_id),
        )
    )
    latest = select(func.max(other.sequence)).where(other.dossier_id == analysis.dossier_id).correlate(analysis)
    in_current = known.where(analysis.sequence == latest.scalar_subquery())
    return or_(exists(in_current.correlate(DocumentPrediction)), not_(exists(known.correlate(DocumentPrediction))))
