import { ref } from "vue";

import type { DocumentPage } from "@/types/dossier";
import { apiFetch, userMessage } from "@/utils/api";

// La classification de chaque page d'un document, telle que l'analyse **courante** du dossier la retient : une relance
// laisse les anciennes prédictions sur les pages, on ne les lit donc pas directement. La correction d'un instructeur
// prime, un label rejeté ne s'affiche pas.

export interface PageLabel {
  id: string;
  label: string;
  confidence?: number;
  /** Comment le modèle l'a obtenu ; absent pour un label ajouté à la main. */
  method?: "texte" | "image";
  state: "modèle" | "validé" | "corrigé" | "rejeté";
  /** De quoi décider : la prédiction (absente pour un label ajouté à la main) et la version lue. */
  predictionId?: string;
  versionId?: string;
  /** Ajouté à la main : se corrige et se retire, sans prédiction à juger. */
  manual?: boolean;
  /** La page d'exemple reconnue, pour un label obtenu à l'image. */
  example?: NonNullable<DocumentPage["predictions"]>[number]["example"];
}

/** Les labels par numéro de page, à partir des éléments d'une analyse (forme de l'API). */
export function labelsByPage(elements: any[], documentId: string, pages: DocumentPage[]): Map<number, PageLabel[]> {
  const predictions = new Map(pages.flatMap((p) => (p.predictions ?? []).map((q) => [q.id, q] as const)));
  const result = new Map<number, PageLabel[]>();
  for (const element of elements) {
    const retained = element.retained_version;
    if (element.kind !== "classification" || element.document_id !== documentId || !retained) continue;
    if (!retained.value?.label) continue;
    const prediction = predictions.get(element.latest_model_version?.prediction_id ?? retained.prediction_id);
    const source = prediction?.source;
    const manual = !element.latest_model_version && !retained.prediction_id;
    const state =
      retained.validation_status === "rejeté"
        ? "rejeté"
        : retained.validation_status === "validé"
          ? "validé"
          : retained.origin === "instructor" && !manual
            ? "corrigé"
            : "modèle";
    const list = result.get(element.first_page_number) ?? [];
    list.push({
      id: element.id,
      label: retained.value.label,
      // La confiance est celle du modèle : elle ne dit rien d'une valeur choisie par une personne.
      confidence: state === "corrigé" ? undefined : (retained.confidence ?? undefined),
      // De même pour la méthode : un label corrigé ne vient ni du texte ni de l'image.
      method: source && state !== "corrigé" ? (source === "visual" ? "image" : "texte") : undefined,
      state,
      predictionId: prediction?.id,
      versionId: retained.id,
      manual: manual || undefined,
      example: state !== "corrigé" ? prediction?.example : undefined,
    });
    result.set(element.first_page_number, list);
  }
  return result;
}

export function usePageClassifications(dossierId: string) {
  /** `null` tant qu'on ne sait pas, ou si le dossier n'a pas d'analyse : rien à dire des pages. */
  const labels = ref<Map<number, PageLabel[]> | null>(null);
  const error = ref("");
  /** Les éléments de l'analyse courante, tels que l'API les donne : les valeurs en ont aussi besoin. */
  const elements = ref<any[]>([]);
  /** L'analyse courante : son identifiant, et si elle est figée (plus aucune décision). */
  const analysis = ref<{ id: string; frozen: boolean } | null>(null);

  async function load(documentId: string, pages: DocumentPage[]) {
    error.value = "";
    try {
      const base = `/api/dossiers/${dossierId}/analyses-dossier`;
      const [latest] = await apiFetch<any[]>(base);
      if (!latest) return;
      const current = await apiFetch<any>(`${base}/${latest.id}`);
      analysis.value = { id: current.id, frozen: current.status === "figée" };
      elements.value = current.elements ?? [];
      labels.value = labelsByPage(elements.value, documentId, pages);
    } catch (e) {
      error.value = userMessage(e, "Impossible de charger les résultats de l'analyse.");
    }
  }

  return { labels, elements, analysis, error, load };
}
