/**
 * Maquette (#100) : les jugements sur les résultats d'une analyse, gardés en mémoire.
 *
 * Rien n'est effacé : la prédiction du modèle reste, et chaque jugement **s'ajoute** aux précédents, de chaque
 * personne. L'avis d'une personne est son dernier jugement.
 */
import { ref } from "vue";

import type { ElementVerdict, Verdict, VerdictReason } from "@/types/quality";

const ME = "Vous";
const verdicts = ref<ElementVerdict[]>([]);
let counter = 0;

function add(elementId: string, versionId: string, verdict: Verdict, reason: VerdictReason | null, comment: string, authorName: string) {
  counter += 1;
  verdicts.value = [
    ...verdicts.value,
    {
      id: `verdict-${counter}`,
      elementId,
      versionId,
      verdict,
      reason: verdict === "correct" ? null : reason,
      comment: comment.trim(),
      authorName,
      createdAt: new Date(Date.now() + counter).toISOString(),
    },
  ];
}

/** Maquette : l'avis d'un collègue, pour voir l'affichage à plusieurs. */
export function seedColleagueVerdict(elementId: string, verdict: Verdict, reason: VerdictReason | null = null) {
  if (!verdicts.value.some((v) => v.elementId === elementId)) add(elementId, "v", verdict, reason, "", "Instructeur B");
}

export function useElementVerdicts() {
  /** Tous les jugements, le plus récent d'abord. */
  const history = (elementId: string) =>
    verdicts.value.filter((v) => v.elementId === elementId).sort((a, b) => b.createdAt.localeCompare(a.createdAt));

  /** Le dernier jugement de chaque personne. */
  const opinions = (elementId: string) => {
    const latest = new Map<string, ElementVerdict>();
    for (const v of history(elementId)) if (!latest.has(v.authorName)) latest.set(v.authorName, v);
    return [...latest.values()];
  };

  const mine = (elementId: string) => opinions(elementId).find((v) => v.authorName === ME) ?? null;

  const give = (elementId: string, versionId: string, verdict: Verdict, reason: VerdictReason | null, comment: string) =>
    add(elementId, versionId, verdict, reason, comment, ME);

  return { history, opinions, mine, give };
}
