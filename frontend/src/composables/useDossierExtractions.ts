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

interface CurrentAnalysis {
  id?: string;
  /** Une analyse figée ne se corrige plus. */
  frozen: boolean;
  elements: any[];
}

/** L'analyse courante ; sans éléments si le dossier n'en a pas ou qu'elle ne répond pas. */
async function currentAnalysis(dossierId: string): Promise<CurrentAnalysis> {
  try {
    const base = `/api/dossiers/${dossierId}/analyses-dossier`;
    const [latest] = await apiFetch<any[]>(base);
    if (!latest) return { frozen: false, elements: [] };
    const detail = await apiFetch<any>(`${base}/${latest.id}`);
    return { id: latest.id, frozen: detail.status === "figée", elements: detail.elements ?? [] };
  } catch {
    return { frozen: false, elements: [] };
  }
}

/** Un geste sur les objets d'un groupe (voir `useObjectCorrections`). */
export interface ObjectChange {
  elementId?: string;
  versionId?: string;
  field?: string;
  value?: string;
  object: number;
  rejected?: boolean;
  /** Valeur ajoutée : la page du document où elle est écrite. */
  page?: number;
}

export interface SavedElement {
  id: string;
  versionId: string;
}

/** Entités d'un dossier, document par document puis page par page, avec leurs zones. */
export function useDossierExtractions(dossierId: string) {
  const documents = ref<ExtractedDocument[]>([]);
  const groups = ref<ExtractionGroupFields[]>([]);
  const analysisId = ref<string | undefined>(undefined);
  const isLoading = ref(false);
  const error = ref<string | undefined>(undefined);

  async function fetchAll() {
    const data = await apiFetch<any[]>(`/api/dossiers/${dossierId}/extractions`);
    const analysis = await currentAnalysis(dossierId);
    analysisId.value = analysis.frozen ? undefined : analysis.id;
    documents.value = reviseExtractions(data.map(mapDocument), analysis.elements);
    // Un complément : sans eux, les objets s'affichent avec les seuls champs trouvés.
    groups.value = await apiFetch<ExtractionGroupFields[]>(`/api/dossiers/${dossierId}/extraction-groups`).catch(() => []);
  }

  async function load() {
    isLoading.value = true;
    error.value = undefined;
    try {
      await fetchAll();
    } catch (e) {
      error.value = userMessage(e, "Impossible de charger les documents extraits.");
    } finally {
      isLoading.value = false;
    }
  }

  /** Enregistre un geste puis relit les résultats, sans masquer la vue. Lève une erreur au message lisible. */
  async function saveObjects(documentId: string, groupName: string, changes: ObjectChange[]): Promise<SavedElement[]> {
    try {
      const saved = await apiFetch<any[]>(`/api/dossiers/${dossierId}/analyses-dossier/${analysisId.value}/objects`, {
        method: "POST",
        body: JSON.stringify({
          document_id: documentId,
          group_name: groupName,
          changes: changes.map((change) => ({
            element_id: change.elementId,
            base_version_id: change.versionId,
            definition_name: change.field,
            value: change.value,
            object: change.object,
            rejected: !!change.rejected,
            page_number: change.page,
          })),
        }),
      });
      return saved.map((element) => ({ id: element.id, versionId: element.retained_version.id }));
    } catch (e) {
      throw new Error(userMessage(e, "La correction n'a pas été enregistrée."));
    } finally {
      // Après une erreur aussi : quelqu'un d'autre a pu changer ces valeurs.
      await fetchAll().catch(() => {});
    }
  }

  return { documents, groups, analysisId, isLoading, error, load, saveObjects };
}
