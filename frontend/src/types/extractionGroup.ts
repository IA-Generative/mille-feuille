import type { EntityDefinition, EntityZone } from "@/types/analyse";

/** « unique » : un seul objet par document (le requérant). « plusieurs » : autant que le document en contient. */
export type GroupCardinality = "unique" | "plusieurs";

export interface ExtractionGroup {
  id: string;
  name: string;
  instructions: string;
  cardinality: GroupCardinality;
  /** Où chercher : vaut pour tous les champs du groupe. */
  labelIds: string[];
  zones: EntityZone[];
}

export type FieldChange = Partial<Pick<EntityDefinition, "name" | "type" | "definition" | "identifies" | "multiple">>;
