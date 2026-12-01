import { computed } from "vue";

import { useAnalyses } from "@/composables/useAnalyses";
import type { GroupObjectScore, ObjectError } from "@/types/referenceObjects";

/**
 * Mesure par objet des groupes d'une analyse.
 *
 * Données simulées (#783) : les groupes et leurs champs sont ceux de l'analyse, les chiffres sont **inventés**.
 */
export function useReferenceObjects(analyseId: () => string) {
  const { getById, fetchAnalyse } = useAnalyses();
  const analyse = computed(() => getById(analyseId()));

  const load = async () => {
    if (!analyse.value) await fetchAnalyse(analyseId()).catch(() => {});
  };

  const groups = computed<GroupObjectScore[]>(() => {
    const extraction = analyse.value?.extraction;
    return (extraction?.groups ?? []).flatMap((group) => {
      const names = extraction!.entities.filter((entity) => entity.groupId === group.id).map((entity) => entity.name);
      return names.length ? [invented(group.name, names)] : [];
    });
  });

  return { groups, load };
}

function invented(name: string, fields: string[]): GroupObjectScore {
  const second = fields[1] ?? fields[0];
  const error = (id: number, type: ObjectError["type"], object: number, field: string | null, expected: string | null, found: string | null) => ({
    id: `${name}-${id}`,
    type,
    object: `${name} ${object}`,
    field,
    expected,
    found,
    documentName: "document-fictif.pdf",
    page: id + 1,
  });
  return {
    name,
    objects: { expected: 24, found: 21, missed: 3, extra: 1 },
    fields: fields.map((field, index) => ({
      name: field,
      right: 20 - index * 2,
      misplaced: index === 1 ? 3 : index === 2 ? 1 : 0,
      extra: index % 2,
      missed: 3 + index,
    })),
    errors: [
      error(1, "valeur mal placée", 2, second, "valeur de l'objet 2", "rendue dans l'objet 1"),
      error(2, "objet manqué", 3, null, "objet entier", null),
      error(3, "valeur fausse", 1, fields[0], "valeur attendue", "autre valeur"),
      error(4, "objet en trop", 4, null, null, "objet entier"),
      error(5, "valeur manquée", 2, second, "valeur attendue", null),
    ],
  };
}
