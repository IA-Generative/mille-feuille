/** Ce qu'il faut écrire dans le fichier ODT pour reprendre les objets d'un groupe d'extraction (#784). */
export interface TemplateGroup {
  name: string;
  single: boolean;
  fields: string[];
}

// Un modèle écrit `objet.clé` : ces noms désigneraient les fonctions du moteur (même liste que le serveur).
const TAKEN = new Set(["clear", "copy", "fromkeys", "get", "items", "keys", "pop", "popitem", "setdefault", "update", "values"]);

/**
 * Un nom utilisable dans le fichier : sans accent, espace ni ponctuation, qui ne commence pas par un chiffre et n'est pas
 * réservé. Même règle que le serveur (`placeholder_key`).
 */
export function placeholderKey(name: string): string {
  const key = name
    .normalize("NFD")
    .replace(/\p{Diacritic}/gu, "")
    .toLowerCase()
    .replace(/[^a-z0-9]+/g, "_")
    .replace(/^_+|_+$/g, "");
  return !key || /^\d/.test(key) || TAKEN.has(key) ? `champ_${key}`.replace(/_$/, "") : key;
}

/** Les clés des champs, toutes différentes. */
export function fieldKeys(fields: string[]): string[] {
  const used = new Set<string>();
  return fields.map((field) => {
    const base = placeholderKey(field);
    let key = base;
    for (let index = 2; used.has(key); index++) key = `${base}_${index}`;
    used.add(key);
    return key;
  });
}

export interface GroupBlock {
  /** La liste des objets, ou l'objet d'un groupe unique : le nom à déclarer comme champ du modèle. */
  name: string;
  /** Pour un groupe unique : à coller où l'on veut. */
  placeholders: string[];
  /** Pour un groupe répété : les trois lignes du tableau, colonne par colonne. */
  rows: string[][];
}

export function groupBlock(group: TemplateGroup): GroupBlock {
  const name = placeholderKey(group.name);
  const keys = fieldKeys(group.fields);
  if (group.single) return { name, placeholders: keys.map((key) => `{{ ${name}.${key} }}`), rows: [] };
  const only = (text: string) => [text, ...keys.slice(1).map(() => "")];
  return {
    name,
    placeholders: [],
    rows: [only(`{%tr for objet in ${name} %}`), keys.map((key) => `{{ objet.${key} }}`), only("{%tr endfor %}")],
  };
}
