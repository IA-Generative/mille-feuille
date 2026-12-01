import type { ExtractedDocument, ExtractionGroupFields } from "@/types/dossierExtraction";

export interface ObjectValue {
  value: string;
  /** Première page où elle apparaît ; 0 : saisie à la main, sur aucune page. */
  page: number;
  outOfScope: boolean;
  review?: boolean;
  reviewReason?: string;
  /** Les éléments d'analyse qui portent cette valeur : un geste les concerne tous. */
  elements?: { id: string; versionId: string }[];
}

export interface ObjectTable {
  name: string;
  single: boolean;
  fields: string[];
  rows: { number: number; cells: ObjectValue[][] }[];
  /** Plus grand numéro d'objet déjà utilisé, retraits compris. */
  highest?: number;
}

/** Ce qu'il y a à revoir dans un groupe, une ligne par objet et par raison. */
export function reviewNotes(table: ObjectTable): string[] {
  return table.rows.flatMap((row) => {
    const reasons = new Set(row.cells.flat().flatMap((value) => (value.review && value.reviewReason ? [value.reviewReason] : [])));
    const label = table.single ? table.name : `${table.name} ${row.number}`;
    return [...reasons].map((reason) => `${label} : ${reason}`);
  });
}

/**
 * Les valeurs d'un document rangées par groupe et par objet. Les champs sont ceux de l'analyse, complétés par ceux
 * trouvés (l'analyse a pu changer depuis l'extraction). Une valeur à plusieurs pages n'apparaît qu'une fois.
 */
export function objectTables(document: ExtractedDocument, groups: ExtractionGroupFields[]): ObjectTable[] {
  const found = new Map<string, Map<number, Map<string, ObjectValue[]>>>();
  const seen = new Set<string>();
  const pages = [...document.pages, { pageNumber: 0, entities: document.unpaged ?? [] }];
  for (const page of pages) {
    for (const entity of page.entities) {
      if (!entity.groupName || !entity.groupObject || seen.has(entity.id)) continue;
      seen.add(entity.id);
      const objects = found.get(entity.groupName) ?? new Map<number, Map<string, ObjectValue[]>>();
      found.set(entity.groupName, objects);
      const fields = objects.get(entity.groupObject) ?? new Map<string, ObjectValue[]>();
      objects.set(entity.groupObject, fields);
      const values = fields.get(entity.name) ?? [];
      fields.set(entity.name, values);
      let item = values.find((known) => known.value === entity.value);
      if (!item) {
        item = { value: entity.value, page: page.pageNumber, outOfScope: entity.inScope === false };
        values.push(item);
      }
      if (entity.review) item.review = true;
      if (entity.reviewReason) item.reviewReason = entity.reviewReason;
      if (entity.elementId && entity.versionId) (item.elements ??= []).push({ id: entity.elementId, versionId: entity.versionId });
    }
  }

  // Un groupe dont tous les objets ont été retirés reste affiché : on peut encore y ajouter, ou annuler.
  for (const name of Object.keys(document.objectNumbers ?? {})) if (!found.has(name)) found.set(name, new Map());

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
      highest: Math.max(document.objectNumbers?.[name] ?? 0, ...objects.map(([number]) => number)),
    };
  });
}
