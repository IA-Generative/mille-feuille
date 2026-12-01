import type { EntityType, EntityZone } from "@/types/analyse";

/** « unique » : un seul objet par document (le requérant). « plusieurs » : autant que le document en contient. */
export type GroupCardinality = "unique" | "plusieurs";

/**
 * Un champ d'un groupe : une entité déjà définie (`entityId`), ou un champ créé dans le groupe. Une entité rangée dans un
 * groupe n'est plus dans la liste : son nom, son type et sa définition se modifient ici.
 */
export interface GroupField {
  id: string;
  entityId: string | null;
  name: string;
  type: EntityType;
  definition: string;
  /** Il identifie l'objet : deux lignes qui ont la même valeur sont le même objet (groupes répétés). */
  identifies: boolean;
  /** Le champ prend plusieurs valeurs pour un même objet (les articles invoqués, par exemple). */
  multiple: boolean;
}

export interface ExtractionGroup {
  id: string;
  name: string;
  instructions: string;
  cardinality: GroupCardinality;
  fields: GroupField[];
  labelIds: string[];
  zones: EntityZone[];
}

export type FieldChange = Partial<Pick<GroupField, "name" | "type" | "definition" | "identifies" | "multiple">>;
