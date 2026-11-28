/**
 * Maquette (#101, #102) : métriques FICTIVES au format prévu pour l'API. Aucun nom de personne ni contenu réel.
 */
import { computed, ref } from "vue";

import type { AnalyseMetrics, AuditedAnswer, ChatMetrics } from "@/types/quality";

const ANALYSE_VERSIONS: AnalyseMetrics[] = [
  {
    version: "v4",
    model: "llama-3.3-70b-instruct",
    definitions: [
      { kind: "classification", name: "Pièce d'identité", results: 120, judged: 64, correct: 58, corrected: 5, rejected: 1, added: 0 },
      { kind: "classification", name: "Justificatif de domicile", results: 98, judged: 40, correct: 29, corrected: 9, rejected: 2, added: 0 },
      { kind: "classification", name: "Avis d'imposition", results: 45, judged: 12, correct: 12, corrected: 0, rejected: 0, added: 0 },
      { kind: "entity", name: "Nom du demandeur", results: 118, judged: 70, correct: 61, corrected: 8, rejected: 0, added: 1 },
      { kind: "entity", name: "Adresse", results: 102, judged: 51, correct: 33, corrected: 14, rejected: 1, added: 3 },
      { kind: "entity", name: "Date de naissance", results: 110, judged: 20, correct: 19, corrected: 1, rejected: 0, added: 0 },
    ],
    examples: [
      { name: "Adresse", modelValue: "12 rue des Lilas", retainedValue: "12 rue des Lilas, 75000 Exempleville", documentName: "justificatif.pdf", page: 1, dossierId: "d1" },
      { name: "Justificatif de domicile", modelValue: "Facture", retainedValue: "Justificatif de domicile", documentName: "edf.pdf", page: 1, dossierId: "d2" },
      { name: "Nom du demandeur", modelValue: "SARL Exemple", retainedValue: "Camille Exemple", documentName: "demande.pdf", page: 2, dossierId: "d3" },
    ],
    technical: { dossiers: 124, failedSteps: 3, documentsWithoutText: 7, medianSeconds: 84, tokensPerDossier: 18400 },
  },
  {
    version: "v3",
    model: "llama-3.3-70b-instruct",
    definitions: [
      { kind: "classification", name: "Pièce d'identité", results: 80, judged: 50, correct: 41, corrected: 8, rejected: 1, added: 0 },
      { kind: "classification", name: "Justificatif de domicile", results: 60, judged: 35, correct: 20, corrected: 13, rejected: 2, added: 0 },
      { kind: "entity", name: "Nom du demandeur", results: 78, judged: 45, correct: 36, corrected: 9, rejected: 0, added: 2 },
      { kind: "entity", name: "Adresse", results: 70, judged: 40, correct: 21, corrected: 17, rejected: 2, added: 4 },
    ],
    examples: [],
    technical: { dossiers: 82, failedSteps: 6, documentsWithoutText: 5, medianSeconds: 97, tokensPerDossier: 21300 },
  },
];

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

export function useAnalyseMetrics() {
  const versions = ANALYSE_VERSIONS.map((m) => m.version);
  const selected = ref(versions[0]!);
  const compared = ref("");
  const metrics = computed(() => ANALYSE_VERSIONS.find((m) => m.version === selected.value)!);
  const comparison = computed(() => ANALYSE_VERSIONS.find((m) => m.version === compared.value) ?? null);
  return { versions, selected, compared, metrics, comparison };
}

export function useChatMetrics() {
  return { metrics: ref(CHAT), audit: ref(AUDIT) };
}
