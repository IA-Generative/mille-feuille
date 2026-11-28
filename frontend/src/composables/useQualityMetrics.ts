/**
 * Métriques de qualité : celles d'une analyse (#102, branchées), et celles du chat (#101, encore FICTIVES).
 */
import { ref, watch } from "vue";

import type { AnalyseMetrics, AuditedAnswer, ChatMetrics } from "@/types/quality";
import { apiFetch, userMessage } from "@/utils/api";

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

const mapEntry = (api: any) => ({
  messageId: api.message_id,
  dossierId: api.dossier_id,
  dossierName: api.dossier_name,
  analyseName: api.analyse_name ?? "Sans analyse",
  ratedAt: api.rated_at,
  reasons: api.reasons,
  comment: api.comment,
});

/** Qualité du chat (#101), super admins : les chiffres, la liste à auditer, et une réponse ouverte à la demande. */
export function useChatMetrics() {
  const metrics = ref<ChatMetrics | null>(null);
  const audit = ref<AuditedAnswer[]>([]);
  const error = ref("");

  async function load(days = 30) {
    error.value = "";
    try {
      const [data, page] = await Promise.all([
        apiFetch<any>(`/api/admin/chat-quality?days=${days}`),
        apiFetch<any>("/api/admin/chat-quality/audit?page_size=20"),
      ]);
      metrics.value = {
        answers: data.answers,
        up: data.up,
        down: data.down,
        reasons: data.reasons,
        medianSeconds: data.median_seconds,
        slowSeconds: data.slow_seconds,
        errorRate: data.error_rate,
        toolCallsPerAnswer: data.tool_calls_per_answer,
        tokensByModel: data.tokens_by_model,
      };
      audit.value = page.items.map((item: any) => ({ ...mapEntry(item), question: "", answer: "", sources: [], steps: [], model: "" }));
    } catch (failure) {
      error.value = userMessage(failure, "Les chiffres du chat n'ont pas pu être lus.");
    }
  }

  /** Ouvre une réponse : la lecture est inscrite au journal du dossier. */
  async function open(messageId: string): Promise<AuditedAnswer> {
    const api = await apiFetch<any>(`/api/admin/chat-quality/audit/${messageId}`);
    return {
      ...mapEntry(api),
      question: api.question,
      answer: api.answer,
      sources: api.sources,
      steps: api.steps.map((s: any) => ({ tool: s.tool, durationMs: s.duration_ms })),
      model: api.model ?? "",
    };
  }

  return { metrics, audit, error, load, open };
}
