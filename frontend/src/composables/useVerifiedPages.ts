import { ref } from "vue";

import { apiFetch, userMessage } from "@/utils/api";

// Les pages « vérifiées en entier » : tout ce qu'il fallait y trouver a été vu par une personne. C'est ce qui permet de
// mesurer ce que le modèle manque.

export function useVerifiedPages(dossierId: string) {
  const verified = ref(new Set<string>());
  const busy = ref(false);
  const error = ref("");

  async function load() {
    try {
      const data = await apiFetch<{ page_id: string }[]>(`/api/dossiers/${dossierId}/verified-pages`);
      verified.value = new Set(data.map((row) => row.page_id));
    } catch {
      verified.value = new Set();
    }
  }

  async function set(pageIds: string[], value: boolean) {
    busy.value = true;
    error.value = "";
    try {
      for (const pageId of pageIds) {
        await apiFetch(`/api/dossiers/${dossierId}/pages/${pageId}/verification`, {
          method: "PUT",
          body: JSON.stringify({ verified: value }),
        });
      }
    } catch (e) {
      error.value = userMessage(e, "La page n'a pas pu être marquée.");
    } finally {
      // Relu aussi après un échec au milieu d'un document : on montre ce qui est vraiment enregistré.
      await load();
      busy.value = false;
    }
  }

  return { verified, busy, error, load, set };
}
