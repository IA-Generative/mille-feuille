// Jeu de référence d'une analyse (#743). Le serveur donnera des comptes ; les taux se calculent à l'affichage.

export interface ReferenceVersion {
  number: number;
  createdAt: string;
  author: string;
  pages: number;
  dossiers: number;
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
  kind: "classification" | "entity";
  name: string;
  /** N'existe plus dans la définition de l'analyse : signalé, pas effacé. */
  removed?: boolean;
}

export interface ReferenceError {
  id: string;
  type: "missed" | "extra" | "wrong";
  name: string;
  expected: string | null;
  found: string | null;
  documentName: string;
  page: number;
}

/** La mesure d'une version de l'analyse sur une version du jeu. */
export interface AnalyseVersionScores {
  analyseVersion: string;
  scores: DefinitionScore[];
}

export interface Measure {
  scores: DefinitionScore[];
  errors: ReferenceError[];
}
