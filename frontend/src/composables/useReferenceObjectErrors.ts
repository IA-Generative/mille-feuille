import { ref, watch } from "vue";

import { usePageSize } from "@/composables/usePageSize";
import type { ObjectError, ObjectErrorType } from "@/types/referenceObjects";
import { apiFetch, userMessage } from "@/utils/api";

// Les erreurs par objet d'un groupe, filtrées et paginées par le serveur.

export function useReferenceObjectErrors(analyseId: () => string, measureId: () => string | null, group: () => string | null) {
  const items = ref<ObjectError[]>([]);
  const total = ref(0);
  /** Erreurs dans des dossiers que la personne ne voit pas. */
  const hidden = ref(0);
  const type = ref<"" | ObjectErrorType>("");
  const pageIndex = ref(0);
  const pageSize = usePageSize();
  const error = ref("");
  let asked = 0;

  async function load() {
    const [id, name] = [measureId(), group()];
    const request = ++asked;
    if (!id || !name) {
      [items.value, total.value, hidden.value] = [[], 0, 0];
      return;
    }
    const query = new URLSearchParams({ group: name, page: String(pageIndex.value + 1), page_size: String(pageSize.value) });
    if (type.value) query.set("type", type.value);
    try {
      const data = await apiFetch<any>(`/api/analyses/${analyseId()}/reference-set/measures/${id}/object-errors?${query}`);
      // Une réponse en retard ne remplace pas celle de la demande suivante.
      if (request !== asked) return;
      items.value = data.items.map((e: any) => ({
        ...e,
        dossierId: e.dossier_id,
        documentId: e.document_id,
        documentName: e.document_name,
      }));
      [total.value, hidden.value] = [data.total, data.hidden];
      error.value = "";
    } catch (e) {
      error.value = userMessage(e, "Impossible de charger les erreurs par objet.");
    }
  }

  watch(
    [measureId, group, type, pageSize],
    () => {
      if (pageIndex.value) pageIndex.value = 0;
      else void load();
    },
    { immediate: true },
  );
  watch(pageIndex, () => void load());

  return { items, total, hidden, type, pageIndex, pageSize, error };
}
