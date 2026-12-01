import type { EntityDefinition, EntityType } from "@/types/analyse";
import type { GroupCardinality } from "@/types/extractionGroup";

// Valeurs inventées, seulement pour montrer la forme du résultat.
const SAMPLES: Record<EntityType, [string, string]> = {
  texte: ["Exemple A", "Exemple B"],
  date: ["2026-02-02", "2026-03-14"],
  nombre: ["4", "2"],
  booléen: ["oui", "non"],
  identifiant: ["REF-0001", "REF-0002"],
};

/**
 * Lignes d'exemple d'un groupe : une pour un groupe unique, deux pour un groupe répété. La seconde laisse un champ vide,
 * quand il n'identifie pas l'objet : une information absente reste vide.
 */
export function previewRows(cardinality: GroupCardinality, fields: Pick<EntityDefinition, "type" | "identifies" | "multiple">[]): string[][] {
  const row = (index: 0 | 1) =>
    fields.map((field) => (field.multiple ? SAMPLES[field.type].join(", ") : SAMPLES[field.type][index]));
  if (cardinality === "unique") return [row(0)];
  const second = row(1);
  let blank = -1;
  fields.forEach((field, index) => {
    if (!field.identifies) blank = index;
  });
  if (blank >= 0 && fields.length > 1) second[blank] = "";
  return [row(0), second];
}
