/** Rectangle sur la page, coordonnées normalisées (0 à 1, origine en haut à gauche). */
export interface ExtractionBox {
  xMin: number;
  yMin: number;
  xMax: number;
  yMax: number;
}

/** Le texte brut de la page sur lequel repose une valeur, et son intervalle de caractères dans la page. */
export interface ExtractionPassage {
  text: string;
  charStart: number;
  charEnd: number;
}

export interface ExtractedEntity {
  id: string;
  name: string;
  value: string;
  confidence?: number;
  /** `textual` (LLM), `rag` (agent de recherche) ou `gliner` (ancienne méthode). */
  source: string;
  /** Trouvée là où la définition le demande (`true`) ou ailleurs (`false`) ; absent : rien de demandé. */
  inScope?: boolean;
  /** Champ d'un groupe d'extraction : l'objet auquel la valeur appartient (« Infraction 2 »). */
  object?: string;
  groupName?: string;
  groupObject?: number;
  /** L'élément d'analyse de la valeur et sa version retenue : de quoi la corriger. */
  elementId?: string;
  versionId?: string;
  /** Correction à revoir après une relance, ou valeur dont l'extraction doute. */
  review?: boolean;
  /** Pourquoi elle est à revoir. */
  reviewReason?: string;
  /** Numéros de toutes les pages de l'entité. */
  pages: number[];
  /** Où la valeur se trouve sur cette page ; vide si elle n'a pas pu être localisée. */
  boxes: ExtractionBox[];
  /** Texte brut de cette page sur lequel repose la valeur (sémantique : la valeur peut être reformulée). */
  passages: ExtractionPassage[];
}

/** Un groupe d'extraction de l'analyse du dossier et ses champs. */
export interface ExtractionGroupFields {
  name: string;
  cardinality: "unique" | "plusieurs";
  fields: string[];
}

export interface ExtractedPage {
  id: string;
  pageNumber: number;
  hasScreenshot: boolean;
  entities: ExtractedEntity[];
}

export interface ExtractedDocument {
  id: string;
  name: string;
  pages: ExtractedPage[];
  /** Valeurs de groupes saisies à la main, qui ne sont sur aucune page. */
  unpaged?: ExtractedEntity[];
  /** Par groupe, le plus grand numéro d'objet déjà utilisé, retraits compris : un nouvel objet prend le suivant. */
  objectNumbers?: Record<string, number>;
}
