import { describe, expect, it } from "vitest";

import { forgetEntity, linkedNamesOf, linkEntities, linkedTo, unlinkEntities, withLinkedIds } from "@/composables/useEntityLinks";
import type { EntityDefinition } from "@/types/analyse";

function entity(id: string): EntityDefinition {
  return { id, name: id, definition: "", type: "texte", nature: "sémantique", labelIds: [], zones: [] };
}

describe("useEntityLinks", () => {
  it("lie dans les deux sens, sans doublon ni lien sur soi-même", () => {
    const entities = [entity("nom"), entity("avocat")];

    linkEntities(entities, "nom", "avocat");
    linkEntities(entities, "avocat", "nom");
    linkEntities(entities, "nom", "nom");

    expect(entities.map((item) => item.linkedIds)).toEqual([["avocat"], ["nom"]]);
    expect(linkedTo(entities, entities[0]).map((item) => item.id)).toEqual(["avocat"]);
  });

  it("retire le lien des deux côtés", () => {
    const entities = [entity("nom"), entity("avocat")];
    linkEntities(entities, "nom", "avocat");

    unlinkEntities(entities, "avocat", "nom");

    expect(entities.map((item) => item.linkedIds)).toEqual([[], []]);
  });

  it("passe des noms de l'API aux identifiants, et retour après un renommage", () => {
    const read = withLinkedIds([entity("nom"), entity("avocat")], [["avocat", "inconnue"], ["nom"]]);

    expect(read.map((item) => item.linkedIds)).toEqual([["avocat"], ["nom"]]);
    read[1].name = "conseil";
    expect(linkedNamesOf(read, read[0])).toEqual(["conseil"]);
  });

  it("oublie une entité supprimée", () => {
    const entities = [entity("nom"), entity("avocat"), entity("prenom")];
    linkEntities(entities, "nom", "avocat");
    linkEntities(entities, "nom", "prenom");

    forgetEntity(entities, "avocat");

    expect(entities[0].linkedIds).toEqual(["prenom"]);
  });
});
