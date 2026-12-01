import type { EntityType, EntityZone } from "@/types/analyse";

/** « unique » : un seul objet par document (le requérant). « plusieurs » : autant que le document en contient. */
export type GroupCardinality = "unique" | "plusieurs";

/** Un champ d'un groupe : une entité déjà définie (`entityId`), ou un champ créé dans le groupe. */
export interface GroupField {
  id: string;
  entityId: string | null;
  /** Renseignés pour un champ créé dans le groupe ; ceux de l'entité font foi sinon. */
  name: string;
  type: EntityType;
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
