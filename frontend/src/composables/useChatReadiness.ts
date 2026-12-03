/**
 * Le chat d'un dossier n'est utilisable que lorsque ses documents sont prêts : texte extrait (OCR) puis embedding.
 * Relit `GET /api/dossiers/{id}/chat-readiness` toutes les 3 s tant que ce n'est pas le cas, puis s'arrête.
 */
import { computed, onBeforeUnmount, ref, watch, type Ref } from "vue";

import { apiFetch } from "@/utils/api";

interface ChatReadiness {
  ready: boolean;
  extracting: number;
  indexing: number;
}

const POLL_MS = 3_000;

export function useChatReadiness(dossierId: Ref<string>) {
  const state = ref<ChatReadiness>({ ready: true, extracting: 0, indexing: 0 });
  let timer: ReturnType<typeof setTimeout> | null = null;
  let stopped = false;

  async function refresh() {
    if (timer) clearTimeout(timer);
    try {
      state.value = await apiFetch<ChatReadiness>(`/api/dossiers/${dossierId.value}/chat-readiness`);
    } catch {
      // En cas d'erreur réseau on ne bloque pas : le serveur refuse de toute façon un envoi trop tôt.
      state.value = { ready: true, extracting: 0, indexing: 0 };
    }
    if (!stopped && !state.value.ready) timer = setTimeout(refresh, POLL_MS);
  }

  watch(dossierId, () => {
    if (timer) clearTimeout(timer);
    void refresh();
  }, { immediate: true });
  onBeforeUnmount(() => {
    stopped = true;
    if (timer) clearTimeout(timer);
  });

  /** Raison affichée à la place de la zone de saisie, ou `null` quand le chat est disponible. */
  const blockedReason = computed(() => {
    const { ready, extracting, indexing } = state.value;
    if (ready) return null;
    if (extracting > 0) return `Lecture des documents en cours (${extracting} restant${extracting > 1 ? "s" : ""})…`;
    return `Indexation en cours (${indexing} document${indexing > 1 ? "s" : ""})…`;
  });

  return { blockedReason, refresh };
}
