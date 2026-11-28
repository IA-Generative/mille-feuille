/**
 * Les jugements sur les résultats d'une analyse (#100), partagés par la conversation et la page d'analyse.
 *
 * Rien n'est effacé : la prédiction du modèle reste, et chaque jugement **s'ajoute** aux précédents, de chaque
 * personne. L'avis d'une personne est son dernier jugement.
 */
import { ref } from "vue";

import type { ElementVerdict, Verdict, VerdictReason } from "@/types/quality";
import { apiFetch } from "@/utils/api";

const verdicts = ref<ElementVerdict[]>([]);
let loadedFor = "";

const mapVerdict = (api: any): ElementVerdict => ({
  id: api.id,
  elementId: api.element_id,
  versionId: api.version_id,
  verdict: api.verdict,
  reason: api.reason,
  comment: api.comment,
  authorId: api.author_id,
  authorName: api.mine ? "Vous" : (api.author_name ?? "Une autre personne"),
  mine: api.mine,
  createdAt: api.created_at,
});

const base = (dossierId: string, analysisId: string) => `/api/dossiers/${dossierId}/analyses-dossier/${analysisId}`;

/** Charge les jugements d'une analyse (une seule fois par analyse, sauf `force`). */
export async function loadVerdicts(dossierId: string, analysisId: string, force = false) {
  if (!force && loadedFor === analysisId) return;
  loadedFor = analysisId;
  verdicts.value = (await apiFetch<any[]>(`${base(dossierId, analysisId)}/verdicts`)).map(mapVerdict);
}

export function useElementVerdicts() {
  /** Tous les jugements, le plus récent d'abord. */
  const history = (elementId: string) =>
    verdicts.value.filter((v) => v.elementId === elementId).sort((a, b) => b.createdAt.localeCompare(a.createdAt));

  /** Le dernier jugement de chaque personne. */
  const opinions = (elementId: string) => {
    const latest = new Map<string, ElementVerdict>();
    for (const v of history(elementId)) if (!latest.has(v.authorId)) latest.set(v.authorId, v);
    return [...latest.values()];
  };

  const mine = (elementId: string) => opinions(elementId).find((v) => v.mine) ?? null;

  async function give(
    target: { dossierId: string; analysisId: string; elementId: string },
    verdict: Verdict,
    reason: VerdictReason | null,
    comment: string,
  ) {
    const created = await apiFetch<any>(`${base(target.dossierId, target.analysisId)}/elements/${target.elementId}/verdicts`, {
      method: "POST",
      body: JSON.stringify({ verdict, reason: verdict === "correct" ? null : reason, comment }),
    });
    verdicts.value = [mapVerdict(created), ...verdicts.value];
  }

  return { history, opinions, mine, give };
}
