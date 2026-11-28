/** Les cartes de relecture de la conversation (#100) : une par étape terminée de l'analyse courante. */
import { ref } from "vue";

import { loadVerdicts } from "@/composables/useElementVerdicts";
import { apiFetch } from "@/utils/api";

export interface ReviewItem {
  elementId: string;
  versionId: string;
  name: string;
  value: string;
  documentName: string | null;
  page: number | null;
  confidence: number | null;
}

export interface ReviewCard {
  id: string;
  step: "classification" | "entity";
  analysisId: string;
  finishedAt: string | null;
  items: ReviewItem[];
}

const mapCard = (api: any): ReviewCard => ({
  id: api.id,
  step: api.step,
  analysisId: api.analysis_id,
  finishedAt: api.finished_at,
  items: api.items.map((i: any) => ({
    elementId: i.element_id,
    versionId: i.version_id,
    name: i.name,
    value: i.value,
    documentName: i.document_name,
    page: i.page,
    confidence: i.confidence,
  })),
});

export function useReviewCards(dossierId: string) {
  const cards = ref<ReviewCard[]>([]);

  /** Un échec n'empêche pas la conversation : les cartes ne sont qu'une aide. */
  async function load() {
    try {
      const found = (await apiFetch<any[]>(`/api/dossiers/${dossierId}/analyse-dossier/review`)).map(mapCard);
      if (found[0]) await loadVerdicts(dossierId, found[0].analysisId, true);
      cards.value = found;
    } catch {
      cards.value = [];
    }
  }

  return { cards, load };
}
