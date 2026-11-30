// Jeu de référence d'une analyse (#743). Le serveur donnera des comptes ; les taux se calculent à l'affichage.

export interface ReferenceVersion {
  number: number;
  createdAt: string;
  author: string;
  pages: number;
  dossiers: number;
}

export interface ReferenceAvailable {
  pages: number;
  dossiers: number;
  /** Pages vérifiées qui ne seraient pas prises, par raison. */
  setAside: { pending: number; unfinished: number; outdated: number };
}

export interface Counts {
  /** Attendus et trouvés. */
  right: number;
  /** Trouvés mais pas attendus (ou faux). */
  extra: number;
  /** Attendus mais pas trouvés. */
  missed: number;
}

export interface DefinitionScore extends Counts {
  /** Identifiant de la classe ou de l'entité : stable quand on la renomme. */
  id: string;
  kind: "classification" | "entity";
  name: string;
  /** Change quand sa définition ou son type est modifié. */
  revision: number;
  /** Faux : aucune page vérifiée ne la couvre (ajoutée après la relecture), il n'y a rien à mesurer. */
  covered: boolean;
}

export interface ReferenceError {
  /** La même erreur sur la même page garde le même identifiant d'une version à l'autre. */
  id: string;
  type: "missed" | "extra" | "wrong";
  name: string;
  expected: string | null;
  found: string | null;
  documentName: string;
  page: number;
}

/** La mesure d'une version de l'analyse sur une version du jeu. */
export interface Measure {
  analyseVersion: string;
  scores: DefinitionScore[];
  errors: ReferenceError[];
}
