import { describe, expect, it } from "vitest";

import { entityWarnings } from "@/composables/useEntityTips";

const keys = (nature: "entité" | "sémantique", definition: string, type: "texte" | "booléen" = "texte") =>
  entityWarnings({ nature, type, definition }).map((warning) => warning.key);

describe("entityWarnings", () => {
  it("signale une négation dans une définition simple", () => {
    expect(keys("entité", "Nom du requérant. Jamais celui de l'avocat.")).toEqual(["negation"]);
    expect(keys("entité", "Adresse. Pas celle du cabinet.")).toEqual(["negation"]);
  });

  it("ne confond pas une négation avec un mot qui la contient", () => {
    expect(keys("entité", "Numéro de passeport du titulaire, délivré à Paris.")).toEqual([]);
  });

  it("signale un booléen de nature simple", () => {
    expect(keys("entité", "", "booléen")).toEqual(["boolean"]);
  });

  it("ne signale rien pour une entité sémantique", () => {
    expect(keys("sémantique", "Jamais celui de l'avocat.", "booléen")).toEqual([]);
  });
});
