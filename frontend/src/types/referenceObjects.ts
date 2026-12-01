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
  type: ObjectErrorType;
  /** Numéro de l'objet attendu, ou trouvé pour un objet en trop. */
  object: number;
  field: string | null;
  expected: string | null;
  found: string | null;
  dossierId: string;
  documentId: string;
  documentName: string;
  page: number;
}

export interface GroupObjectScore {
  name: string;
  objects: { expected: number; found: number; missed: number; extra: number };
  fields: FieldObjectScore[];
  /** Nombre d'erreurs ; elles se lisent page par page. */
  errors: number;
}
