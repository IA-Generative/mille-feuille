import { computed, ref, watch } from "vue";
import { useRoute, useRouter } from "vue-router";

import type { Dossier } from "@/types/dossier";

// La liseuse d'un dossier, ouverte depuis la liste de ses documents ou par l'adresse (`?document=<id>&page=<n>`).

export function useViewerFromUrl(dossier: () => Dossier | undefined) {
  const route = useRoute();
  const router = useRouter();
  const documentId = ref<string | null>(null);
  const page = ref<number | undefined>();

  const wanted = computed(() => (typeof route.query.document === "string" ? route.query.document : null));
  const document = computed(() => dossier()?.documents.find((d) => d.id === documentId.value));
  /** L'adresse désigne un document que le dossier n'a pas (ou plus). */
  const missing = computed(() => {
    const documents = dossier()?.documents;
    return !!wanted.value && !!documents && !documents.some((d) => d.id === wanted.value);
  });

  watch(
    [wanted, () => route.query.page],
    ([id, number]) => {
      page.value = Number(number) || undefined;
      documentId.value = id;
    },
    { immediate: true },
  );

  function open(id: string) {
    page.value = undefined;
    documentId.value = id;
  }

  /** Fermer retire le document de l'adresse sans ajouter d'étape à l'historique : « retour » ramène d'où l'on vient. */
  async function close() {
    documentId.value = null;
    if (!wanted.value) return;
    const { document: _document, page: _page, ...query } = route.query;
    await router.replace({ query });
  }

  return { document, page, missing, open, close };
}
