import { computed, ref } from "vue";

import type { AnalyseVersionScores, DefinitionScore, Measure, ReferenceVersion } from "@/types/referenceSet";

// DONNÉES FICTIVES (#743) : rien n'est lu ni enregistré. Les signatures sont celles de la future API.

type Row = [right: number, extra: number, missed: number];
const NAMES = [
  ["classification", "Contrat de location"],
  ["classification", "Pièce d'identité"],
  ["entity", "loyer"],
  ["entity", "date de prise d'effet"],
  ["entity", "ancienne référence"],
] as const;

/** Les versions de l'analyse, de la plus ancienne à celle en cours, mesurées sur les mêmes pages. */
const BY_ANALYSE_VERSION: [string, Row[]][] = [
  ["v1", [[11, 4, 7], [8, 1, 4], [8, 5, 10], [11, 2, 7], [2, 1, 2]]],
  ["v2", [[14, 3, 4], [10, 0, 2], [10, 4, 8], [12, 1, 6], [2, 0, 2]]],
  ["v3", [[16, 3, 2], [11, 0, 1], [12, 4, 6], [13, 1, 5], [2, 0, 2]]],
  ["v4", [[18, 1, 0], [11, 0, 1], [15, 2, 3], [12, 1, 6], [2, 0, 2]]],
];

/** Un jeu plus petit : moins de cas attendus, à proportion. */
function measured(row: Row, index: number, share: number): DefinitionScore {
  const [right, extra, missed] = row;
  const expected = Math.round((right + missed) * share);
  const found = Math.min(expected, Math.round(right * share));
  const [kind, name] = NAMES[index];
  return { kind, name, right: found, extra: Math.round(extra * share), missed: expected - found, removed: index === 4 };
}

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
  /** Ce qu'une nouvelle version prendrait aujourd'hui. */
  const available = ref({ pages: 42, dossiers: 8, setAside: 3 });
  const selected = ref(4);
  const compared = ref("");

  /** Chaque version de l'analyse sur la version du jeu choisie. */
  const evolution = computed<AnalyseVersionScores[]>(() => {
    const share = (versions.value.find((v) => v.number === selected.value)?.pages ?? 34) / 34;
    return BY_ANALYSE_VERSION.map(([analyseVersion, rows]) => ({
      analyseVersion,
      scores: rows.map((row, i) => measured(row, i, share)),
    }));
  });
  const current = computed(() => evolution.value[evolution.value.length - 1]);
  const earlier = computed(() => evolution.value.slice(0, -1).map((e) => e.analyseVersion));
  const measure = computed<Measure>(() => ({ scores: current.value.scores, errors: ERRORS }));
  const comparison = computed(() => evolution.value.find((e) => e.analyseVersion === compared.value) ?? null);

  function freeze() {
    const number = (versions.value[0]?.number ?? 0) + 1;
    versions.value = [
      { number, createdAt: new Date().toISOString(), author: "Vous", pages: available.value.pages, dossiers: available.value.dossiers },
      ...versions.value,
    ];
    selected.value = number;
  }

  return { versions, available, selected, compared, current, earlier, measure, comparison, evolution, freeze };
}
