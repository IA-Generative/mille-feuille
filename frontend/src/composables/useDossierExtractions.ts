import { ref } from "vue";

import { reviseExtractions } from "@/composables/reviseExtractions";
import type { ExtractedDocument, ExtractionGroupFields } from "@/types/dossierExtraction";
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
        object: entity.group_name ? `${entity.group_name} ${entity.group_object}` : undefined,
        groupName: entity.group_name ?? undefined,
        groupObject: entity.group_object ?? undefined,
        pages: entity.pages,
        passages: (entity.passages ?? []).map((p: any) => ({ text: p.text, charStart: p.char_start, charEnd: p.char_end })),
        boxes: entity.boxes.map((b: any) => ({ xMin: b.x_min, yMin: b.y_min, xMax: b.x_max, yMax: b.y_max })),
      })),
    })),
  };
}

/** Les éléments de l'analyse courante ; aucun si le dossier n'en a pas ou qu'elle ne répond pas. */
async function currentElements(dossierId: string): Promise<any[]> {
  try {
    const base = `/api/dossiers/${dossierId}/analyses-dossier`;
    const [latest] = await apiFetch<any[]>(base);
    return latest ? ((await apiFetch<any>(`${base}/${latest.id}`)).elements ?? []) : [];
  } catch {
    return [];
  }
}

/** Entités d'un dossier, document par document puis page par page, avec leurs zones. */
export function useDossierExtractions(dossierId: string) {
  const documents = ref<ExtractedDocument[]>([]);
  const groups = ref<ExtractionGroupFields[]>([]);
  const isLoading = ref(false);
  const error = ref<string | undefined>(undefined);

  async function load() {
    isLoading.value = true;
    error.value = undefined;
    try {
      const data = await apiFetch<any[]>(`/api/dossiers/${dossierId}/extractions`);
      documents.value = reviseExtractions(data.map(mapDocument), await currentElements(dossierId));
      // Un complément : sans eux, les objets s'affichent avec les seuls champs trouvés.
      groups.value = await apiFetch<ExtractionGroupFields[]>(`/api/dossiers/${dossierId}/extraction-groups`).catch(() => []);
    } catch (e) {
      error.value = userMessage(e, "Impossible de charger les documents extraits.");
    } finally {
      isLoading.value = false;
    }
  }

  return { documents, groups, isLoading, error, load };
}
