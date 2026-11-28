/** Qualité et métriques (#100, #101, #102) : retours sur les résultats d'analyse et agrégats. */

export type Verdict = "correct" | "incorrect";

export type VerdictReason = "wrong_class" | "wrong_value" | "extra" | "missing" | "wrong_source" | "other";

export const VERDICT_REASONS: Record<VerdictReason, string> = {
  wrong_class: "Mauvaise classe",
  wrong_value: "Valeur erronée",
  extra: "Élément en trop",
  missing: "Élément manquant",
  wrong_source: "Mauvaise page ou source",
  other: "Autre",
};

/** Un jugement sur un résultat, attaché à la version jugée. Il s'ajoute aux autres : rien n'est remplacé ni effacé. */
export interface ElementVerdict {
  id: string;
  elementId: string;
  versionId: string;
  verdict: Verdict;
  reason: VerdictReason | null;
  comment: string;
  authorId: string;
  authorName: string;
  mine: boolean;
  createdAt: string;
}

/** Une ligne des métriques d'une analyse : une classe ou une entité. */
export interface DefinitionMetrics {
  kind: "classification" | "entity";
  name: string;
  results: number;
  judged: number;
  correct: number;
  corrected: number;
  rejected: number;
  added: number;
}

export interface ErrorExample {
  name: string;
  modelValue: string;
  retainedValue: string;
  documentName: string;
  page: number | null;
  dossierId: string;
}

export interface TechnicalMetrics {
  dossiers: number;
  failedSteps: number;
  documentsWithoutText: number;
  medianSeconds: number | null;
  tokensPerDossier: number | null;
}

export interface AnalyseMetrics {
  version: string;
  model: string;
  versions: string[];
  models: string[];
  definitions: DefinitionMetrics[];
  examples: ErrorExample[];
  technical: TechnicalMetrics;
}

export type ChatReason = "incorrect_answer" | "not_useful" | "questionable_sources" | "inappropriate_tone" | "other";

export const CHAT_REASONS: Record<ChatReason, string> = {
  incorrect_answer: "Réponse incorrecte",
  not_useful: "Pas utile",
  questionable_sources: "Sources douteuses",
  inappropriate_tone: "Ton inapproprié",
  other: "Autre",
};

export interface ChatMetrics {
  answers: number;
  up: number;
  down: number;
  reasons: Record<ChatReason, number>;
  medianSeconds: number | null;
  slowSeconds: number | null;
  errorRate: number | null;
  toolCallsPerAnswer: number | null;
  tokensByModel: { model: string; tokens: number }[];
}

/** Une réponse mal notée, pour l'audit (super admins). */
export interface AuditedAnswer {
  messageId: string;
  dossierId: string;
  dossierName: string;
  analyseName: string;
  ratedAt: string;
  reasons: ChatReason[];
  comment: string;
  question: string;
  answer: string;
  sources: string[];
  steps: { tool: string; durationMs: number | null }[];
  model: string;
}
