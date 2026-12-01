import type { ExtractedDocument, ExtractedEntity } from "@/types/dossierExtraction";

// Les résultats d'extraction revus par l'analyse courante : la correction d'une personne remplace la valeur du modèle,
// un résultat rejeté ou retiré disparaît, et les valeurs ajoutées à la main apparaissent sur leur page.

export function reviseExtractions(documents: ExtractedDocument[], elements: any[]): ExtractedDocument[] {
  const entities = elements.filter((e) => e.kind === "entity" && e.retained_version);
  const byPrediction = new Map<string, any>();
  const manual: any[] = [];
  const numbers = new Map<string, Record<string, number>>();
  for (const element of entities) {
    const object = element.retained_version.group_object;
    if (element.group_name && object) {
      const known = numbers.get(element.document_id) ?? {};
      known[element.group_name] = Math.max(known[element.group_name] ?? 0, object);
      numbers.set(element.document_id, known);
    }
    const predictionId = element.latest_model_version?.prediction_id ?? element.retained_version.prediction_id;
    if (predictionId) byPrediction.set(predictionId, element);
    else if (element.retained_version.validation_status !== "rejeté") manual.push(element);
  }

  // Ce que l'élément dit de son objet fait foi : il a pu être déplacé.
  const objectOf = (element: any, fallback: Partial<ExtractedEntity> = {}) => {
    const groupName: string | undefined = element.group_name ?? fallback.groupName;
    const groupObject: number | undefined = element.retained_version.group_object ?? fallback.groupObject;
    return {
      elementId: element.id,
      versionId: element.retained_version.id,
      ...(element.needs_review ? { review: true, ...(element.review_reason ? { reviewReason: element.review_reason } : {}) } : {}),
      ...(groupName && groupObject ? { groupName, groupObject, object: `${groupName} ${groupObject}` } : {}),
    };
  };
  const added = (element: any, pages: number[]): ExtractedEntity => ({
    id: element.id,
    name: element.definition_name ?? "",
    value: String(element.retained_version.value?.value ?? ""),
    source: "manual",
    pages,
    boxes: [],
    passages: [],
    ...objectOf(element),
  });

  return documents.map((document) => ({
    ...document,
    objectNumbers: numbers.get(document.id) ?? {},
    unpaged: manual.filter((e) => e.document_id === document.id && e.group_name && !e.first_page_number).map((e) => added(e, [])),
    pages: document.pages.map((page) => {
      const revised = page.entities.flatMap((entity): ExtractedEntity[] => {
        const element = byPrediction.get(entity.id);
        const retained = element?.retained_version;
        if (!retained) return [entity];
        if (retained.validation_status === "rejeté") return [];
        return [{ ...entity, ...objectOf(element, entity), value: String(retained.value?.value ?? entity.value) }];
      });
      const typed = manual
        .filter((e) => e.document_id === document.id && e.first_page_number === page.pageNumber)
        .map((e) => added(e, [page.pageNumber]));
      return { ...page, entities: [...revised, ...typed] };
    }),
  }));
}
