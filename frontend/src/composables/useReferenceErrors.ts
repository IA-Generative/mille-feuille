import { ref, watch } from "vue";

import { usePageSize } from "@/composables/usePageSize";
import type { ErrorCounts, ReferenceError } from "@/types/referenceSet";
import { apiFetch, userMessage } from "@/utils/api";

// Les erreurs d'une mesure, filtrées et paginées par le serveur ; face à une autre mesure, ce qui a changé.

export function useReferenceErrors(analyseId: () => string, measureId: () => string | null, againstId: () => string | null) {
  const items = ref<ReferenceError[]>([]);
  const total = ref(0);
  /** Erreurs dans des dossiers que la personne ne voit pas. */
  const hidden = ref(0);
  const counts = ref<ErrorCounts | null>(null);
  const type = ref<"" | ReferenceError["type"]>("");
  const pageIndex = ref(0);
  const pageSize = usePageSize();
  const error = ref("");
  let asked = 0;

  async function load() {
    const id = measureId();
    const request = ++asked;
    if (!id) {
      [items.value, total.value, hidden.value, counts.value] = [[], 0, 0, null];
      return;
    }
    const query = new URLSearchParams({ page: String(pageIndex.value + 1), page_size: String(pageSize.value) });
    if (type.value) query.set("type", type.value);
    const against = againstId();
    if (against) query.set("against", against);
    try {
      const data = await apiFetch<any>(`/api/analyses/${analyseId()}/reference-set/measures/${id}/errors?${query}`);
      // Une réponse en retard ne remplace pas celle de la demande suivante.
      if (request !== asked) return;
      items.value = data.items.map((e: any) => ({
        ...e,
        dossierId: e.dossier_id,
        documentId: e.document_id,
        documentName: e.document_name,
        status: e.status ?? undefined,
      }));
      [total.value, hidden.value, counts.value] = [data.total, data.hidden, data.counts];
      error.value = "";
    } catch (e) {
      error.value = userMessage(e, "Impossible de charger les erreurs.");
    }
  }

  watch([measureId, againstId, type, pageSize], () => {
    if (pageIndex.value) pageIndex.value = 0;
    else void load();
  }, { immediate: true });
  watch(pageIndex, () => void load());

  return { items, total, hidden, counts, type, pageIndex, pageSize, error };
}
