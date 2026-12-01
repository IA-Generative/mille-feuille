import type { ExtractedDocument, ExtractionGroupFields } from "@/types/dossierExtraction";

export interface ObjectValue {
  value: string;
  /** Première page où elle apparaît. */
  page: number;
  outOfScope: boolean;
}

export interface ObjectTable {
  name: string;
  single: boolean;
  fields: string[];
  rows: { number: number; cells: ObjectValue[][] }[];
}

/**
 * Les valeurs d'un document rangées par groupe et par objet. Les champs sont ceux de l'analyse, complétés par ceux
 * trouvés (l'analyse a pu changer depuis l'extraction). Une valeur à plusieurs pages n'apparaît qu'une fois.
 */
export function objectTables(document: ExtractedDocument, groups: ExtractionGroupFields[]): ObjectTable[] {
  const found = new Map<string, Map<number, Map<string, ObjectValue[]>>>();
  const seen = new Set<string>();
  for (const page of document.pages) {
    for (const entity of page.entities) {
      if (!entity.groupName || !entity.groupObject || seen.has(entity.id)) continue;
      seen.add(entity.id);
      const objects = found.get(entity.groupName) ?? new Map<number, Map<string, ObjectValue[]>>();
      found.set(entity.groupName, objects);
      const fields = objects.get(entity.groupObject) ?? new Map<string, ObjectValue[]>();
      objects.set(entity.groupObject, fields);
      const values = fields.get(entity.name) ?? [];
      fields.set(entity.name, values);
      if (!values.some((item) => item.value === entity.value)) {
        values.push({ value: entity.value, page: page.pageNumber, outOfScope: entity.inScope === false });
      }
    }
  }

  const order = groups.map((group) => group.name);
  const names = [...found.keys()].sort((a, b) => (order.indexOf(a) + 1 || order.length + 1) - (order.indexOf(b) + 1 || order.length + 1));
  return names.map((name) => {
    const objects = [...found.get(name)!].sort(([a], [b]) => a - b);
    const declared = groups.find((group) => group.name === name);
    const extra = objects.flatMap(([, fields]) => [...fields.keys()]).filter((field) => !declared?.fields.includes(field));
    const fields = [...(declared?.fields ?? []), ...new Set(extra)];
    return {
      name,
      single: declared ? declared.cardinality === "unique" : objects.length === 1,
      fields,
      rows: objects.map(([number, values]) => ({ number, cells: fields.map((field) => values.get(field) ?? []) })),
    };
  });
}
