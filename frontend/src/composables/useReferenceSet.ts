import { computed, ref } from "vue";

import type { Configuration, Measure, ReferenceVersion } from "@/types/referenceSet";

// DONNÉES FICTIVES (#743) : rien n'est lu ni enregistré. Les signatures sont celles de la future API.

const score = (kind: "classification" | "entity", name: string, right: number, extra: number, missed: number, removed = false) =>
  ({ kind, name, right, extra, missed, removed });

const MEASURES: Record<string, Measure> = {
  current: {
    scores: [
      score("classification", "Contrat de location", 18, 1, 0),
      score("classification", "Pièce d'identité", 11, 0, 1),
      score("entity", "loyer", 15, 2, 3),
      score("entity", "date de prise d'effet", 12, 1, 6),
      score("entity", "ancienne référence", 2, 0, 2, true),
    ],
    errors: [
      { id: "e1", type: "missed", name: "date de prise d'effet", expected: "3 mai 2026", found: null, documentName: "bail-exemple.pdf", page: 1 },
      { id: "e2", type: "wrong", name: "loyer", expected: "850", found: "800", documentName: "bail-exemple.pdf", page: 1 },
      { id: "e3", type: "extra", name: "Contrat de location", expected: null, found: "Contrat de location", documentName: "annexe-exemple.pdf", page: 3 },
    ],
  },
  previous: {
    scores: [
      score("classification", "Contrat de location", 16, 3, 2),
      score("classification", "Pièce d'identité", 11, 0, 1),
      score("entity", "loyer", 12, 4, 6),
      score("entity", "date de prise d'effet", 13, 1, 5),
    ],
    errors: [],
  },
};

export function useReferenceSet() {
  const versions = ref<ReferenceVersion[]>([
    { number: 2, createdAt: "2026-11-28T09:30:00Z", author: "Personne Exemple", pages: 34, dossiers: 6 },
    { number: 1, createdAt: "2026-11-12T14:00:00Z", author: "Personne Exemple", pages: 19, dossiers: 3 },
  ]);
  /** Ce qu'une nouvelle version prendrait aujourd'hui. */
  const available = ref({ pages: 42, dossiers: 8, setAside: 3 });
  const configurations: Configuration[] = [
    { id: "current", label: "Version en cours de l'analyse" },
    { id: "previous", label: "Version précédente" },
  ];
  const selected = ref(2);
  const compared = ref("");

  const measure = computed(() => MEASURES.current);
  const comparison = computed(() => (compared.value ? (MEASURES[compared.value] ?? null) : null));

  function freeze() {
    const number = (versions.value[0]?.number ?? 0) + 1;
    versions.value = [
      { number, createdAt: new Date().toISOString(), author: "Vous", pages: available.value.pages, dossiers: available.value.dossiers },
      ...versions.value,
    ];
    selected.value = number;
  }

  return { versions, available, configurations, selected, compared, measure, comparison, freeze };
}
