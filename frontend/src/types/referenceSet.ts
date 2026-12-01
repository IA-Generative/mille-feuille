import type { GroupObjectScore } from "@/types/referenceObjects";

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
  revision: string;
  /** Faux : aucune page mesurée ne la couvre, il n'y a rien à mesurer. */
  covered: boolean;
}

export interface ReferenceError {
  /** La même erreur sur la même page garde le même identifiant d'une mesure à l'autre. */
  id: string;
  type: "missed" | "extra" | "wrong";
  name: string;
  expected: string | null;
  found: string | null;
  dossierId: string;
  documentId: string;
  documentName: string;
  page: number;
  status?: "new" | "solved" | "still";
}

export interface ErrorCounts {
  new: number;
  solved: number;
  still: number;
}

/** La relance des modèles, dans une version de l'analyse, sur une version du jeu. */
export interface Measure {
  id: string;
  analyseVersion: string;
  status: "en_cours" | "terminée" | "incomplète" | "arrêtée" | "échec";
  models: string[];
  createdAt: string;
  author: string;
  /** Pages à traiter et traitées, toutes étapes confondues. */
  total: number;
  done: number;
  failedPages: number;
  inputTokens: number;
  outputTokens: number;
  /** Vide tant que la mesure n'est pas allée au bout. */
  scores: DefinitionScore[];
  /** Mesure par objet des groupes d'extraction ; absente ou vide : l'analyse n'en a pas. */
  groups?: GroupObjectScore[];
  /** Faux : la version du jeu a été figée avant que les objets soient retenus. */
  objectsAvailable?: boolean;
}
