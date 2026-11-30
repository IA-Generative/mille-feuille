import { computed, ref } from "vue";

import type { Configuration, DefinitionScore, HistoryPoint, Measure, ReferenceVersion } from "@/types/referenceSet";

// DONNÉES FICTIVES (#743) : rien n'est lu ni enregistré. Les signatures sont celles de la future API.

const score = (kind: "classification" | "entity", name: string, right: number, extra: number, missed: number, removed = false) =>
  ({ kind, name, right, extra, missed, removed });

type Row = [right: number, extra: number, missed: number];
const NAMES = [
  ["classification", "Contrat de location"],
  ["classification", "Pièce d'identité"],
  ["entity", "loyer"],
  ["entity", "date de prise d'effet"],
  ["entity", "ancienne référence"],
] as const;
const rows = (...counts: (Row | null)[]) =>
  counts.flatMap((c, i) => (c ? [score(NAMES[i][0], NAMES[i][1], c[0], c[1], c[2], i === 4)] : []));

/** Mesure de chaque version du jeu, de la plus ancienne à la plus récente. */
const HISTORY: Record<number, DefinitionScore[]> = {
  1: rows([7, 3, 2], [5, 1, 1], [4, 3, 5], [5, 1, 3], [1, 1, 2]),
  2: rows([12, 3, 1], [8, 0, 2], [9, 3, 4], [9, 1, 4], [2, 0, 2]),
  3: rows([15, 2, 1], [9, 1, 1], [11, 3, 4], [10, 2, 6], [2, 0, 2]),
  4: rows([18, 1, 0], [11, 0, 1], [15, 2, 3], [12, 1, 6], [2, 0, 2]),
};

const PREVIOUS_CONFIGURATION = [
  score("classification", "Contrat de location", 16, 3, 2),
  score("classification", "Pièce d'identité", 11, 0, 1),
  score("entity", "loyer", 12, 4, 6),
  score("entity", "date de prise d'effet", 13, 1, 5),
];

const ERRORS: Measure["errors"] = [
  { id: "e1", type: "missed", name: "date de prise d'effet", expected: "3 mai 2026", found: null, documentName: "bail-exemple.pdf", page: 1 },
  { id: "e2", type: "wrong", name: "loyer", expected: "850", found: "800", documentName: "bail-exemple.pdf", page: 1 },
  { id: "e3", type: "extra", name: "Contrat de location", expected: null, found: "Contrat de location", documentName: "annexe-exemple.pdf", page: 3 },
];

const version = (number: number, day: string, pages: number, dossiers: number): ReferenceVersion => ({
  number,
  createdAt: `${day}T09:30:00Z`,
  author: "Personne Exemple",
  pages,
  dossiers,
});

export function useReferenceSet() {
  const versions = ref<ReferenceVersion[]>([
    version(4, "2026-11-28", 34, 6),
    version(3, "2026-11-12", 27, 5),
    version(2, "2026-10-20", 19, 3),
    version(1, "2026-10-02", 11, 2),
  ]);
  const history = ref<Record<number, DefinitionScore[]>>({ ...HISTORY });
  /** Ce qu'une nouvelle version prendrait aujourd'hui. */
  const available = ref({ pages: 42, dossiers: 8, setAside: 3 });
  const configurations: Configuration[] = [
    { id: "current", label: "Version en cours de l'analyse" },
    { id: "previous", label: "Version précédente" },
  ];
  const selected = ref(4);
  const compared = ref("");

  const measure = computed<Measure>(() => ({
    scores: history.value[selected.value] ?? [],
    errors: selected.value >= 4 ? ERRORS : [],
  }));
  const comparison = computed(() => (compared.value === "previous" ? { scores: PREVIOUS_CONFIGURATION } : null));
  /** Pour le graphique : dans l'ordre où les versions ont été figées. */
  const evolution = computed<HistoryPoint[]>(() =>
    [...versions.value].reverse().map((v) => ({ version: v, scores: history.value[v.number] ?? [] })),
  );

  function freeze() {
    const number = (versions.value[0]?.number ?? 0) + 1;
    versions.value = [
      { number, createdAt: new Date().toISOString(), author: "Vous", pages: available.value.pages, dossiers: available.value.dossiers },
      ...versions.value,
    ];
    history.value = { ...history.value, [number]: history.value[number - 1] ?? [] };
    selected.value = number;
  }

  return { versions, available, configurations, selected, compared, measure, comparison, evolution, freeze };
}
