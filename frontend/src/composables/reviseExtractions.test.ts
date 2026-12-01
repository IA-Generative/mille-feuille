import { describe, expect, it } from "vitest";

import { reviseExtractions } from "./reviseExtractions";

const entity = (id: string, value: string) => ({ id, name: "loyer", value, source: "textual", pages: [1], boxes: [], passages: [] });
const documents = [
  {
    id: "doc-1",
    name: "bail.pdf",
    pages: [{ id: "p1", pageNumber: 1, hasScreenshot: false, entities: [entity("a", "800"), entity("b", "900"), entity("c", "950")] }],
  },
];
const element = (predictionId: string | null, version: Record<string, unknown>, extra: Record<string, unknown> = {}) => ({
  id: `e-${predictionId}`,
  kind: "entity",
  document_id: "doc-1",
  first_page_number: 1,
  latest_model_version: predictionId ? { prediction_id: predictionId } : null,
  retained_version: version,
  ...extra,
});

describe("résultats d'extraction revus", () => {
  it("applique les corrections, retire les rejets et ajoute les valeurs saisies", () => {
    const [document] = reviseExtractions(documents, [
      element("a", { value: { value: "850" } }),
      element("b", { value: { value: "900" }, validation_status: "rejeté" }),
      element(null, { value: { value: "1 600" } }, { id: "m", definition_name: "caution" }),
    ]);
    expect(document.pages[0].entities.map((e) => [e.value, e.source])).toEqual([
      ["850", "textual"],
      ["950", "textual"],
      ["1 600", "manual"],
    ]);
  });

  it("laisse les résultats tels quels sans analyse", () => {
    expect(reviseExtractions(documents, [])[0].pages[0].entities).toHaveLength(3);
  });
});

describe("objets des groupes", () => {
  it("suit l'objet de l'élément, garde les valeurs sans page et les numéros retirés", () => {
    const grouped = (object: number, extra: Record<string, unknown> = {}) => ({
      id: "v",
      value: { value: "850" },
      group_object: object,
      ...extra,
    });
    const [document] = reviseExtractions(documents, [
      element("a", grouped(2), { group_name: "Loyer", needs_review: true }),
      element("b", grouped(7, { validation_status: "rejeté" }), { group_name: "Loyer" }),
      element(null, grouped(2), { id: "m", group_name: "Loyer", definition_name: "caution", first_page_number: null }),
    ]);

    expect(document.pages[0].entities[0]).toMatchObject({ groupObject: 2, object: "Loyer 2", elementId: "e-a", review: true });
    expect(document.unpaged).toHaveLength(1);
    expect(document.objectNumbers).toEqual({ Loyer: 7 });
  });
});
