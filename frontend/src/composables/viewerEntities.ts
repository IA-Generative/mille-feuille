import type { DocumentPage, PagePrediction } from "@/types/dossier";

// Les valeurs d'une page : ses prédictions d'entités (le serveur ne rend que celles qui comptent), revues par
// l'analyse courante — la correction d'un instructeur prime, une valeur rejetée disparaît. S'y ajoutent les valeurs
// saisies à la main sur cette page, qui n'ont pas de zone.

export interface PageEntity {
  id: string;
  name: string;
  value: string;
  confidence?: number;
  /** « IA », « extraction simple » ou « ajoutée à la main ». */
  origin: string;
  state: "modèle" | "validé" | "corrigé" | "rejeté";
  predictionId?: string;
  elementId?: string;
  versionId?: string;
  /** La zone montrée a été redessinée par une personne. */
  zoneCorrected?: boolean;
  /** Ajoutée à la main : elle se corrige et se retire, sans prédiction à juger. */
  manual?: boolean;
  outOfScope: boolean;
  /** Objet d'un groupe d'extraction auquel la valeur appartient (« Infraction 2 »). */
  object?: string;
  groupName?: string;
  groupObject?: number;
  boxes: NonNullable<PagePrediction["boxes"]>;
  passages: NonNullable<PagePrediction["passages"]>;
}

const ORIGINS: Record<string, string> = { rag: "extraction par recherche", gliner: "extraction simple", textual: "IA" };

const versionState = (version: any): PageEntity["state"] => {
  if (version?.validation_status === "rejeté") return "rejeté";
  if (version?.validation_status === "validé") return "validé";
  return version?.origin === "instructor" ? "corrigé" : "modèle";
};

/** L'objet d'une valeur : ce que dit l'élément fait foi (elle a pu être déplacée), sinon la prédiction. */
function objectOf(element: any, predicted?: string): Pick<PageEntity, "object" | "groupName" | "groupObject"> {
  const [name, number] = [element?.group_name, element?.retained_version?.group_object];
  if (name && number) return { object: `${name} ${number}`, groupName: name, groupObject: number };
  const found = predicted?.match(/^(.*) (\d+)$/);
  return found ? { object: predicted, groupName: found[1], groupObject: Number(found[2]) } : {};
}

/** Hors groupe d'abord, puis par groupe et numéro d'objet ; par nom et valeur à l'intérieur. */
const byObjectThenName = (a: PageEntity, b: PageEntity) =>
  (a.groupName ?? "").localeCompare(b.groupName ?? "", "fr") ||
  (a.groupObject ?? 0) - (b.groupObject ?? 0) ||
  a.name.localeCompare(b.name, "fr") ||
  a.value.localeCompare(b.value, "fr");

export function entitiesOfPage(page: DocumentPage, documentId: string, elements: any[]): PageEntity[] {
  const entityElements = elements.filter((e) => e.kind === "entity" && e.retained_version);
  const elementOf = new Map<string, any>();
  for (const element of entityElements) {
    const predictionId = element.latest_model_version?.prediction_id ?? element.retained_version.prediction_id;
    if (predictionId) elementOf.set(predictionId, element);
  }

  const result: PageEntity[] = [];
  for (const prediction of page.predictions ?? []) {
    if (prediction.kind !== "entity") continue;
    const element = elementOf.get(prediction.id);
    const retained = element?.retained_version;
    const decision = prediction.validations?.at(-1);
    // L'analyse fait foi ; sans élément (dossier sans analyse), la dernière décision sur la prédiction.
    const state = retained ? versionState(retained) : decision ? (decision.status as PageEntity["state"]) : "modèle";
    const value = retained?.value?.value ?? decision?.correctedValue ?? prediction.value ?? "";
    // La zone redessinée de la version retenue remplace celles du modèle, sur la page où elle a été tracée.
    const boxId = retained ? retained.bounding_box_id : decision?.box?.id;
    const drawn = prediction.validations?.map((v) => v.box).find((b) => b?.id === boxId && b?.pageId === page.id);
    const boxes = drawn ? [{ xMin: drawn.xMin, yMin: drawn.yMin, xMax: drawn.xMax, yMax: drawn.yMax }] : (prediction.boxes ?? []);
    result.push({
      id: prediction.id,
      name: prediction.name ?? "",
      value: String(value),
      confidence: state === "corrigé" ? undefined : prediction.confidence,
      origin: ORIGINS[prediction.source] ?? prediction.source,
      state,
      predictionId: prediction.id,
      elementId: element?.id,
      versionId: retained?.id,
      outOfScope: prediction.inScope === false,
      ...objectOf(element, prediction.object),
      // Une valeur rejetée reste dans la liste, sans zone ni surlignage.
      boxes: state === "rejeté" ? [] : boxes,
      zoneCorrected: !!drawn && state !== "rejeté",
      passages: state === "rejeté" ? [] : (prediction.passages ?? []),
    });
  }
  for (const element of entityElements) {
    const retained = element.retained_version;
    const byHand = !element.latest_model_version && !retained.prediction_id;
    if (!byHand || element.document_id !== documentId || element.first_page_number !== page.pageNumber) continue;
    const rejected = retained.validation_status === "rejeté";
    const box = (page.boundingBoxes ?? []).find((b) => b.id === retained.bounding_box_id);
    result.push({
      id: element.id,
      elementId: element.id,
      versionId: retained.id,
      manual: true,
      name: element.definition_name ?? "",
      value: String(retained.value?.value ?? ""),
      origin: "ajoutée à la main",
      state: rejected ? "rejeté" : "modèle",
      outOfScope: false,
      ...objectOf(element),
      boxes: box && !rejected ? [{ xMin: box.xMin, yMin: box.yMin, xMax: box.xMax, yMax: box.yMax }] : [],
      passages: element.passage && !rejected ? [{ start: element.passage.char_start, end: element.passage.char_end }] : [],
    });
  }
  return result.sort(byObjectThenName);
}
