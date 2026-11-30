import type { ExtractedDocument, ExtractedEntity } from "@/types/dossierExtraction";

// Les résultats d'extraction revus par l'analyse courante : la correction d'une personne remplace la valeur du modèle,
// un résultat rejeté ou retiré disparaît, et les valeurs ajoutées à la main apparaissent sur leur page.

export function reviseExtractions(documents: ExtractedDocument[], elements: any[]): ExtractedDocument[] {
  const entities = elements.filter((e) => e.kind === "entity" && e.retained_version);
  const byPrediction = new Map<string, any>();
  const manual: any[] = [];
  for (const element of entities) {
    const predictionId = element.latest_model_version?.prediction_id ?? element.retained_version.prediction_id;
    if (predictionId) byPrediction.set(predictionId, element);
    else if (element.retained_version.validation_status !== "rejeté") manual.push(element);
  }

  return documents.map((document) => ({
    ...document,
    pages: document.pages.map((page) => {
      const revised = page.entities.flatMap((entity): ExtractedEntity[] => {
        const retained = byPrediction.get(entity.id)?.retained_version;
        if (!retained) return [entity];
        if (retained.validation_status === "rejeté") return [];
        return [{ ...entity, value: String(retained.value?.value ?? entity.value) }];
      });
      const added = manual
        .filter((e) => e.document_id === document.id && e.first_page_number === page.pageNumber)
        .map((e): ExtractedEntity => ({
          id: e.id,
          name: e.definition_name ?? "",
          value: String(e.retained_version.value?.value ?? ""),
          source: "manual",
          pages: [page.pageNumber],
          boxes: [],
          passages: [],
        }));
      return { ...page, entities: [...revised, ...added] };
    }),
  }));
}
