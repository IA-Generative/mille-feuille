from app.models.analyse import Analyse
from app.schemas.dossier import (
    InternalAgentOut,
    InternalAnalyseOut,
    InternalClassificationOut,
    InternalEntityDefinitionOut,
    InternalExtractionGroupOut,
    InternalExtractionOut,
    InternalKnowledgeCollectionOut,
    InternalLabelDefinitionOut,
)
from app.services.label_example_pages import internal_examples

# Ce que les agents ne lisent pas des définitions : les clés S3 des pages d'exemple ne servent qu'aux workers.
AGENT_EXCLUDED = {"classification": {"labels": {"__all__": {"examples"}}}}


def build_internal_analyse(analyse: Analyse) -> InternalAnalyseOut:
    """Les définitions d'une analyse telles que les travaux les lisent : labels, entités, agents, collections."""
    return InternalAnalyseOut(
        id=analyse.id,
        classification=InternalClassificationOut(
            prompt=analyse.classification_prompt,
            multi_label=analyse.multi_label,
            labels=[
                InternalLabelDefinitionOut(
                    id=label.id,
                    name=label.name,
                    definition=label.definition,
                    examples=internal_examples(label.examples),
                )
                for label in analyse.labels
            ],
        ),
        extraction=InternalExtractionOut(
            prompt=analyse.extraction_prompt,
            entities=[InternalEntityDefinitionOut.model_validate(entity) for entity in analyse.entities],
            groups=[InternalExtractionGroupOut(**group) for group in analyse.extraction_groups or []],
        ),
        agents=[InternalAgentOut.model_validate(agent) for agent in analyse.agents],
        knowledge_collections=[
            InternalKnowledgeCollectionOut.model_validate(item) for item in analyse.knowledge_collections
        ],
    )
