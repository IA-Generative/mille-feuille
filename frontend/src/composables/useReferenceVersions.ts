import { ref } from "vue";

import type { ReferenceAvailable, ReferenceVersion } from "@/types/referenceSet";
import { apiFetch, userMessage } from "@/utils/api";

// Les versions figées du jeu de référence d'une analyse (#761), et ce qu'une nouvelle prendrait.

const toVersion = (api: any): ReferenceVersion => ({
  number: api.number,
  createdAt: api.created_at,
  author: api.created_by_name ?? "",
  pages: api.pages,
  dossiers: api.dossiers,
});

export function useReferenceVersions(analyseId: () => string) {
  /** La plus récente d'abord ; `null` tant qu'on ne sait pas. */
  const versions = ref<ReferenceVersion[] | null>(null);
  const available = ref<ReferenceAvailable | null>(null);
  const selected = ref<number | null>(null);
  const busy = ref(false);
  const error = ref("");
  const base = () => `/api/analyses/${analyseId()}/reference-set`;

  async function load() {
    error.value = "";
    try {
      const [list, preview] = await Promise.all([
        apiFetch<any[]>(`${base()}/versions`),
        apiFetch<any>(`${base()}/preview`),
      ]);
      versions.value = list.map(toVersion);
      available.value = { pages: preview.pages, dossiers: preview.dossiers, setAside: preview.set_aside };
      selected.value ??= versions.value[0]?.number ?? null;
    } catch (e) {
      error.value = userMessage(e, "Impossible de charger le jeu de référence.");
    }
  }

  /** Rend le numéro de la version créée, ou null si elle ne l'a pas été. */
  async function freeze(): Promise<number | null> {
    if (busy.value) return null;
    busy.value = true;
    error.value = "";
    try {
      const created = toVersion(await apiFetch(`${base()}/versions`, { method: "POST" }));
      selected.value = created.number;
      await load();
      return created.number;
    } catch (e) {
      error.value = userMessage(e, "La version n'a pas pu être figée.");
      return null;
    } finally {
      busy.value = false;
    }
  }

  return { versions, available, selected, busy, error, load, freeze };
}
