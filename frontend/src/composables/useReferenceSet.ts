import { computed, ref } from "vue";

import type { DefinitionScore, Measure, ReferenceError, ReferenceVersion } from "@/types/referenceSet";

// DONNÉES FICTIVES (#743) : rien n'est lu ni enregistré. Les signatures sont celles de la future API.

const score = (
  id: string,
  name: string,
  [right, extra, missed]: [number, number, number],
  { revision = 1, covered = true } = {},
): DefinitionScore => ({
  id,
  kind: id.startsWith("l") ? "classification" : "entity",
  name,
  revision,
  covered,
  right,
  extra,
  missed,
});

const error = (id: string, type: ReferenceError["type"], name: string, expected: string | null, found: string | null, page = 1) => ({
  id,
  type,
  name,
  expected,
  found,
  documentName: page === 3 ? "annexe-exemple.pdf" : "bail-exemple.pdf",
  page,
});

const missedDate = error("e1", "missed", "date de prise d'effet", "3 mai 2026", null);
const wrongRent = error("e2", "wrong", "loyer mensuel", "850", "800");
const extraLease = error("e3", "extra", "Contrat de location", null, "Contrat de location", 3);
const missedIdentity = error("e4", "missed", "Pièce d'identité", "Pièce d'identité", null, 2);

/** De la plus ancienne version de l'analyse à celle en cours, mesurées sur les mêmes pages. */
const MEASURES: Measure[] = [
  {
    analyseVersion: "v2",
    scores: [
      score("l1", "Contrat de location", [14, 3, 4]),
      score("l2", "Pièce d'identité", [10, 0, 2]),
      score("e1", "loyer", [10, 4, 8]),
      score("e2", "date de prise d'effet", [12, 1, 6]),
      score("e3", "ancienne référence", [2, 0, 2]),
    ],
    errors: [missedDate, wrongRent, extraLease, missedIdentity],
  },
  {
    analyseVersion: "v3",
    scores: [
      score("l1", "Contrat de location", [16, 3, 2]),
      score("l2", "Pièce d'identité", [11, 0, 1]),
      score("e1", "loyer", [12, 4, 6]),
      score("e2", "date de prise d'effet", [13, 1, 5]),
      score("e3", "ancienne référence", [2, 0, 2]),
    ],
    errors: [wrongRent, extraLease, missedIdentity],
  },
  {
    analyseVersion: "v4",
    scores: [
      score("l1", "Contrat de location", [18, 1, 0]),
      score("l2", "Pièce d'identité", [11, 0, 1]),
      score("e1", "loyer mensuel", [15, 2, 3], { revision: 2 }),
      score("e2", "date de prise d'effet", [12, 1, 6]),
      score("e4", "dépôt de garantie", [5, 1, 2]),
      score("e5", "type de bail", [0, 0, 0], { covered: false }),
    ],
    errors: [missedDate, extraLease, missedIdentity],
  },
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
    version(2, "2026-11-28", 34, 6),
    version(1, "2026-11-12", 19, 3),
  ]);
  /** Ce qu'une nouvelle version prendrait aujourd'hui. */
  const available = ref({ pages: 42, dossiers: 8, setAside: 3 });
  const selected = ref(2);
  const compared = ref("");

  const measure = computed(() => MEASURES[MEASURES.length - 1]);
  const earlier = computed(() => MEASURES.slice(0, -1).map((m) => m.analyseVersion).reverse());
  const comparison = computed(() => MEASURES.find((m) => m.analyseVersion === compared.value) ?? null);

  function freeze() {
    const number = (versions.value[0]?.number ?? 0) + 1;
    versions.value = [
      { number, createdAt: new Date().toISOString(), author: "Vous", pages: available.value.pages, dossiers: available.value.dossiers },
      ...versions.value,
    ];
    selected.value = number;
  }

  return { versions, available, selected, compared, earlier, measure, comparison, freeze };
}
