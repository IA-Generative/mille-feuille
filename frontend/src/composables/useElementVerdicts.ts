/** Maquette (#100) : retours sur les résultats d'une analyse, gardés en mémoire. L'API les rattachera à la version. */
import { ref } from "vue";

import type { ElementVerdict, Verdict, VerdictReason } from "@/types/quality";

const verdicts = ref<ElementVerdict[]>([]);

export function useElementVerdicts() {
  const current = (elementId: string) =>
    verdicts.value.filter((v) => v.elementId === elementId).sort((a, b) => b.createdAt.localeCompare(a.createdAt))[0] ?? null;

  const history = (elementId: string) =>
    verdicts.value.filter((v) => v.elementId === elementId).sort((a, b) => b.createdAt.localeCompare(a.createdAt));

  function give(elementId: string, versionId: string, verdict: Verdict, reason: VerdictReason | null, comment: string) {
    verdicts.value = [
      ...verdicts.value,
      {
        id: `v-${verdicts.value.length + 1}`,
        elementId,
        versionId,
        verdict,
        reason: verdict === "correct" ? null : reason,
        comment: comment.trim(),
        authorName: "Vous",
        createdAt: new Date(Date.now() + verdicts.value.length).toISOString(),
      },
    ];
  }

  /** Restaurer remet un ancien retour en tête, comme une nouvelle décision. */
  function restore(elementId: string, verdictId: string) {
    const old = verdicts.value.find((v) => v.id === verdictId);
    if (old) give(elementId, old.versionId, old.verdict, old.reason, old.comment);
  }

  return { current, history, give, restore };
}
