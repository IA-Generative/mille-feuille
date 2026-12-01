import type { FieldObjectScore, GroupObjectScore } from "@/types/referenceObjects";

const ratio = (part: number, total: number) => (total ? part / total : null);

/** Une valeur mal placée compte contre la précision **et** le rappel : elle n'est pas là où on l'attend. */
export function fieldRates({ right, misplaced, extra, missed }: FieldObjectScore) {
  return { precision: ratio(right, right + misplaced + extra), recall: ratio(right, right + misplaced + missed) };
}

const plural = (count: number, word: string) => `${count} ${word}${count > 1 ? "s" : ""}`;

/** Ce que disent les comptes, en phrases, sans attribuer l'écart à une cause. */
export function explainGroup(group: GroupObjectScore): string[] {
  const { expected, found, missed, extra } = group.objects;
  const sentences = [`${found} objet(s) « ${group.name} » retrouvé(s) sur ${expected} attendu(s).`];
  if (missed || extra) sentences.push(`${plural(missed, "manqué")}, ${extra} en trop.`);
  const misplaced = group.fields.reduce((sum, field) => sum + field.misplaced, 0);
  if (misplaced) {
    const worst = [...group.fields].sort((a, b) => b.misplaced - a.misplaced)[0];
    sentences.push(`${plural(misplaced, "valeur")} dans le mauvais objet, surtout « ${worst.name} » (${worst.misplaced}).`);
  } else sentences.push("Aucune valeur dans le mauvais objet.");
  return sentences;
}
