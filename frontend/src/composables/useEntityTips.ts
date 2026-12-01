import type { EntityDefinition, EntityNature } from "@/types/analyse";

export interface EntityWarning {
  key: "boolean" | "negation";
  message: string;
}

// Mots entiers seulement (« passeport » ne compte pas), lettres accentuées comprises.
const NEGATION = /(?<!\p{L})(jamais|pas|ni|sauf)(?!\p{L})/iu;

/** Ce qui, dans une entité de nature simple, la ferait mieux traiter par l'IA. Rien pour une entité sémantique. */
export function entityWarnings(entity: Pick<EntityDefinition, "nature" | "type" | "definition">): EntityWarning[] {
  if (entity.nature === "sémantique") return [];
  const warnings: EntityWarning[] = [];
  if (entity.type === "booléen") {
    warnings.push({ key: "boolean", message: "Un oui ou non n'est pas un morceau de texte : l'extraction simple ne sait pas le traiter." });
  }
  if (NEGATION.test(entity.definition)) {
    warnings.push({ key: "negation", message: "La définition dit ce qu'il ne faut pas prendre : l'extraction simple ne comprend pas les négations." });
  }
  return warnings;
}

export const definitionTips: Record<EntityNature, { tips: string[]; example: string }> = {
  sémantique: {
    tips: [
      "Dites de qui ou de quoi il s'agit, et où la trouver.",
      "Nommez les confusions à éviter.",
      "Donnez le format attendu, et précisez s'il faut une valeur ou toutes.",
      "Pour un oui ou non, dites ce qui rend la réponse « vrai ».",
    ],
    example:
      "Nom de famille du requérant, la personne qui conteste la décision (souvent après « POUR : »). Sans le prénom ni la civilité. Ce n'est pas le nom de l'avocat, qui suit « Me » ou « Maître ».",
  },
  entité: {
    tips: ["Restez court et positif : dites ce que c'est, pas ce que ce n'est pas.", "Donnez des exemples de valeurs telles qu'elles sont écrites."],
    example: "Mode d'établissement de l'infraction : AF, AM ou 7C.",
  },
};
