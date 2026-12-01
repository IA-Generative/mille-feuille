/** Mesure par objet d'un groupe d'extraction (#783). Le serveur donnera des comptes ; les taux se calculent à l'affichage. */
export interface FieldObjectScore {
  name: string;
  /** Bonne valeur, dans le bon objet. */
  right: number;
  /** Bonne valeur, rattachée à un autre objet. */
  misplaced: number;
  /** Trouvée mais pas attendue, ou fausse. */
  extra: number;
  /** Attendue mais pas trouvée. */
  missed: number;
}

export type ObjectErrorType = "objet manqué" | "objet en trop" | "valeur mal placée" | "valeur fausse" | "valeur manquée";

export interface ObjectError {
  id: string;
  type: ObjectErrorType;
  /** « Infraction 2 » : le numéro de l'objet attendu, ou trouvé pour un objet en trop. */
  object: string;
  field: string | null;
  expected: string | null;
  found: string | null;
  documentName: string;
  page: number;
}

export interface GroupObjectScore {
  name: string;
  objects: { expected: number; found: number; missed: number; extra: number };
  fields: FieldObjectScore[];
  errors: ObjectError[];
}
