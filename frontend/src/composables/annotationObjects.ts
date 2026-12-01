/** Le choix de l'objet quand on ajoute à la main la valeur d'un champ de groupe (#792). */
export interface ObjectChoice {
  group: string;
  /** Les objets déjà présents dans le document, avec de quoi les reconnaître. */
  objects: { number: number; summary: string }[];
  /** Le numéro que prendrait un nouvel objet : après tous ceux déjà utilisés, retraits compris. */
  next: number;
}

export interface GroupedDefinition {
  id: string;
  name: string;
  group?: string | null;
  /** Un groupe unique n'a qu'un objet : rien à choisir. */
  single?: boolean;
}

const SUMMARY_VALUES = 3;

/**
 * Pour chaque définition d'un groupe répété, les objets du document où ranger une valeur. ``elements`` : les éléments de
 * l'analyse courante ; ``order`` : les champs dans l'ordre de l'analyse, les premiers résument un objet.
 */
export function objectChoices(
  definitions: GroupedDefinition[],
  elements: any[],
  documentId: string,
): Record<string, ObjectChoice> {
  const choices: Record<string, ObjectChoice> = {};
  const order = definitions.map((definition) => definition.name);
  for (const definition of definitions) {
    if (!definition.group || definition.single) continue;
    const mine = elements.filter(
      (e) => e.kind === "entity" && e.document_id === documentId && e.group_name === definition.group && e.retained_version?.group_object,
    );
    const kept = new Map<number, any[]>();
    for (const element of mine) {
      if (element.retained_version.validation_status === "rejeté") continue;
      const number = element.retained_version.group_object;
      kept.set(number, [...(kept.get(number) ?? []), element]);
    }
    const objects = [...kept]
      .sort(([a], [b]) => a - b)
      .map(([number, values]) => ({
        number,
        summary: [...values]
          .sort((a, b) => order.indexOf(a.definition_name) - order.indexOf(b.definition_name))
          .slice(0, SUMMARY_VALUES)
          .map((e) => String(e.retained_version.value?.value ?? ""))
          .join(" · "),
      }));
    const next = Math.max(0, ...mine.map((e) => e.retained_version.group_object)) + 1;
    choices[definition.id] = { group: definition.group, objects, next };
  }
  return choices;
}
