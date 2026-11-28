/**
 * Métriques de qualité : celles d'une analyse (#102, branchées), et celles du chat (#101, encore FICTIVES).
 */
import { ref, watch } from "vue";

import type { AnalyseMetrics, AuditedAnswer, ChatMetrics } from "@/types/quality";
import { apiFetch, userMessage } from "@/utils/api";

const CHAT: ChatMetrics = {
  answers: 1840,
  up: 412,
  down: 96,
  reasons: { incorrect_answer: 41, not_useful: 28, questionable_sources: 15, inappropriate_tone: 2, other: 10 },
  medianSeconds: 6.2,
  slowSeconds: 21.5,
  errorRate: 0.018,
  toolCallsPerAnswer: 1.7,
  tokensByModel: [
    { model: "llama-3.3-70b-instruct", tokens: 3_120_000 },
    { model: "mistral-small", tokens: 640_000 },
  ],
};

const AUDIT: AuditedAnswer[] = [
  {
    messageId: "m1",
    dossierName: "Titre de séjour — Dossier exemple 12",
    analyseName: "Titre de séjour",
    ratedAt: "2026-11-27T10:12:00Z",
    reasons: ["incorrect_answer"],
    comment: "La date limite est fausse.",
    question: "Quelle est la date limite pour compléter le dossier ?",
    answer: "Le dossier doit être complété avant le 3 mars.",
    sources: ["courrier.pdf, page 1"],
    steps: [{ tool: "recherche_dossier", durationMs: 820 }],
    model: "llama-3.3-70b-instruct",
  },
  {
    messageId: "m2",
    dossierName: "Licence de transport — Dossier exemple 7",
    analyseName: "Licence de transport",
    ratedAt: "2026-11-26T15:40:00Z",
    reasons: ["questionable_sources", "not_useful"],
    comment: "",
    question: "Le gérant a-t-il déjà eu une licence ?",
    answer: "Je n'ai pas trouvé cette information dans le dossier.",
    sources: [],
    steps: [
      { tool: "recherche_dossier", durationMs: 640 },
      { tool: "recherche_web", durationMs: 2300 },
    ],
    model: "mistral-small",
  },
];

const mapAnalyseMetrics = (api: any): AnalyseMetrics => ({
  version: api.version ?? "",
  model: api.model ?? "",
  versions: api.versions,
  models: api.models,
  definitions: api.definitions,
  examples: api.examples.map((e: any) => ({
    name: e.name,
    modelValue: e.model_value,
    retainedValue: e.retained_value,
    documentName: e.document_name ?? "",
    page: e.page,
    dossierId: e.dossier_id,
  })),
  technical: {
    dossiers: api.technical.dossiers,
    failedSteps: api.technical.failed_steps,
    documentsWithoutText: api.technical.documents_without_text,
    medianSeconds: api.technical.median_seconds,
    tokensPerDossier: api.technical.tokens_per_dossier,
  },
});

/** Les métriques d'une analyse (#102), et celles d'une autre version pour comparer. */
export function useAnalyseMetrics(analyseId: () => string) {
  const metrics = ref<AnalyseMetrics | null>(null);
  const comparison = ref<AnalyseMetrics | null>(null);
  const selected = ref("");
  const compared = ref("");
  const error = ref("");

  const fetchVersion = async (version: string) => {
    const query = version ? `?version=${encodeURIComponent(version)}` : "";
    return mapAnalyseMetrics(await apiFetch<any>(`/api/analyses/${analyseId()}/quality${query}`));
  };

  async function load() {
    error.value = "";
    try {
      metrics.value = await fetchVersion(selected.value);
      selected.value = metrics.value.version;
    } catch (failure) {
      error.value = userMessage(failure, "Les métriques n'ont pas pu être calculées.");
    }
  }

  watch(selected, (version, previous) => previous !== undefined && previous !== "" && load());
  watch(compared, async (version) => {
    comparison.value = null;
    if (!version) return;
    try {
      comparison.value = await fetchVersion(version);
    } catch {
      comparison.value = null;
    }
  });

  return { metrics, comparison, selected, compared, error, load };
}

export function useChatMetrics() {
  return { metrics: ref(CHAT), audit: ref(AUDIT) };
}
