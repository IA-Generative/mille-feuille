// Découpe un texte aux bornes des passages, pour les surligner sans jamais injecter de HTML. Les positions comptent des
// caractères Unicode, comme le serveur : on découpe par points de code, pas par unités UTF-16.

export interface Range {
  start: number;
  end: number;
  /** Le numéro (indice) de la valeur à laquelle le passage appartient. */
  index: number;
}

export interface Segment {
  text: string;
  /** Les valeurs dont un passage couvre ce fragment (plusieurs si des passages se chevauchent). */
  indexes: number[];
  /** Les valeurs dont un passage commence ici : c'est là que leur numéro s'affiche. */
  starts: number[];
}

export function segments(content: string, ranges: Range[]): Segment[] {
  const chars = Array.from(content);
  // Un passage hors du texte (page relue depuis) est ignoré.
  const valid = ranges.filter((r) => r.start >= 0 && r.start < r.end && r.end <= chars.length);
  const cuts = [...new Set([0, chars.length, ...valid.flatMap((r) => [r.start, r.end])])].sort((a, b) => a - b);
  return cuts.slice(0, -1).map((from, i) => ({
    text: chars.slice(from, cuts[i + 1]).join(""),
    indexes: [...new Set(valid.filter((r) => r.start <= from && from < r.end).map((r) => r.index))],
    starts: [...new Set(valid.filter((r) => r.start === from).map((r) => r.index))],
  }));
}
