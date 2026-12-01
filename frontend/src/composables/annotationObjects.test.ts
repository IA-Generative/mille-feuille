import { describe, expect, it } from "vitest";

import { objectChoices } from "@/composables/annotationObjects";

const definitions = [
  { id: "d", name: "date", group: "Infraction", single: false },
  { id: "l", name: "lieu", group: "Infraction", single: false },
  { id: "n", name: "nom", group: "Requérant", single: true },
  { id: "a", name: "avocat" },
];
const element = (name: string, value: string, object: number, extra: Record<string, unknown> = {}) => ({
  kind: "entity",
  document_id: "doc",
  group_name: "Infraction",
  definition_name: name,
  retained_version: { value: { value }, group_object: object, ...extra },
});

describe("objectChoices", () => {
  it("propose les objets du document, résumés dans l'ordre des champs, et un numéro neuf", () => {
    const elements = [
      element("lieu", "Villefictive", 1),
      element("date", "02/02", 1),
      element("date", "14/03", 2),
      element("date", "retirée", 5, { validation_status: "rejeté" }),
      { ...element("date", "ailleurs", 9), document_id: "autre" },
    ];

    const choices = objectChoices(definitions, elements, "doc");

    expect(Object.keys(choices)).toEqual(["d", "l"]);
    expect(choices.d).toEqual({
      group: "Infraction",
      objects: [
        { number: 1, summary: "02/02 · Villefictive" },
        { number: 2, summary: "14/03" },
      ],
      next: 6,
    });
  });
});
