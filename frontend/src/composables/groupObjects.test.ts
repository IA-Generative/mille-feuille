import { describe, expect, it } from "vitest";

import { objectTables, reviewNotes } from "@/composables/groupObjects";
import type { ExtractedDocument, ExtractedEntity } from "@/types/dossierExtraction";

function entity(id: string, name: string, value: string, object?: number, group = "Infraction"): ExtractedEntity {
  return {
    id,
    name,
    value,
    source: "textual",
    pages: [1],
    boxes: [],
    passages: [],
    ...(object ? { groupName: group, groupObject: object } : {}),
  };
}

const page = (pageNumber: number, entities: ExtractedEntity[]) => ({ id: `p${pageNumber}`, pageNumber, hasScreenshot: false, entities });

const groups = [
  { name: "Requérant", cardinality: "unique" as const, fields: ["nom"] },
  { name: "Infraction", cardinality: "plusieurs" as const, fields: ["date", "lieu"] },
];

describe("objectTables", () => {
  it("range les valeurs par groupe et objet, dans l'ordre de l'analyse, avec les champs vides", () => {
    const document: ExtractedDocument = {
      id: "d",
      name: "doc",
      pages: [
        page(1, [entity("b", "date", "2026-03-14", 2), entity("a", "date", "2026-02-02", 1), entity("x", "avocat", "Me X")]),
        page(2, [entity("a", "date", "2026-02-02", 1), entity("c", "lieu", "Villefictive", 1), entity("n", "nom", "MARTIN", 1, "Requérant")]),
      ],
    };

    const [applicant, offences] = objectTables(document, groups);

    expect([applicant.name, applicant.single]).toEqual(["Requérant", true]);
    expect(offences.fields).toEqual(["date", "lieu"]);
    expect(offences.rows.map((row) => row.cells.map((cell) => cell.map((v) => `${v.value}@${v.page}`)))).toEqual([
      [["2026-02-02@1"], ["Villefictive@2"]],
      [["2026-03-14@1"], []],
    ]);
  });

  it("garde un champ que l'analyse ne déclare plus, et fonctionne sans la liste des groupes", () => {
    const document: ExtractedDocument = { id: "d", name: "doc", pages: [page(1, [entity("a", "points", "4", 1)])] };

    expect(objectTables(document, groups)[0].fields).toEqual(["date", "lieu", "points"]);
    expect(objectTables(document, [])[0]).toMatchObject({ fields: ["points"], single: true });
  });

  it("ne montre rien pour un document sans groupe", () => {
    const document: ExtractedDocument = { id: "d", name: "doc", pages: [page(1, [entity("x", "avocat", "Me X")])] };

    expect(objectTables(document, groups)).toEqual([]);
  });
});

describe("reviewNotes", () => {
  it("says once per object why its values are to review", () => {
    const reason = "Peut-être le même objet que Infraction 2.";
    const doubted = (id: string, name: string) => ({ ...entity(id, name, "x", 1), review: true, reviewReason: reason });
    const document = { id: "d", name: "d", pages: [page(1, [doubted("a", "date"), doubted("b", "lieu"), entity("c", "lieu", "y", 2)])] };

    const [offences] = objectTables(document, groups);

    expect(reviewNotes(offences)).toEqual([`Infraction 1 : ${reason}`]);
  });
});
