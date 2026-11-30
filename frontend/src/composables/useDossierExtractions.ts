import { ref } from "vue";

import type { ExtractedDocument } from "@/types/dossierExtraction";
import { apiFetch, userMessage } from "@/utils/api";

function mapDocument(api: any): ExtractedDocument {
  return {
    id: api.id,
    name: api.name,
    pages: api.pages.map((page: any) => ({
      id: page.page_id,
      pageNumber: page.page_number,
      hasScreenshot: page.has_screenshot,
      entities: page.entities.map((entity: any) => ({
        id: entity.prediction_id,
        name: entity.name,
        value: entity.value,
        confidence: entity.confidence ?? undefined,
        source: entity.source,
        inScope: entity.in_scope ?? undefined,
        pages: entity.pages,
        passages: (entity.passages ?? []).map((p: any) => ({ text: p.text, charStart: p.char_start, charEnd: p.char_end })),
        boxes: entity.boxes.map((b: any) => ({ xMin: b.x_min, yMin: b.y_min, xMax: b.x_max, yMax: b.y_max })),
      })),
    })),
  };
}

/** Entités d'un dossier, document par document puis page par page, avec leurs zones. */
export function useDossierExtractions(dossierId: string) {
  const documents = ref<ExtractedDocument[]>([]);
  const isLoading = ref(false);
  const error = ref<string | undefined>(undefined);

  async function load() {
    isLoading.value = true;
    error.value = undefined;
    try {
      const data = await apiFetch<any[]>(`/api/dossiers/${dossierId}/extractions`);
      documents.value = data.map(mapDocument);
    } catch (e) {
      error.value = userMessage(e, "Impossible de charger les documents extraits.");
    } finally {
      isLoading.value = false;
    }
  }

  return { documents, isLoading, error, load };
}
