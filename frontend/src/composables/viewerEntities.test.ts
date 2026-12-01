import { describe, expect, it } from "vitest";

import { entitiesOfPage } from "./viewerEntities";

const box = { xMin: 0.1, yMin: 0.1, xMax: 0.4, yMax: 0.15 };
const entity = (id: string, value: string, extra: Record<string, unknown> = {}) => ({
  id,
  kind: "entity" as const,
  name: "loyer",
  value,
  source: "textual",
  confidence: 0.9,
  boxes: [box],
  ...extra,
});
const page = (predictions: any[]) => ({ id: "p1", pageNumber: 1, content: "", hasScreenshot: true, predictions });
const element = (predictionId: string, version: Record<string, unknown>) => ({
  id: `e-${predictionId}`,
  kind: "entity",
  document_id: "doc-1",
  first_page_number: 1,
  latest_model_version: { prediction_id: predictionId },
  retained_version: { origin: "model", validation_status: null, ...version },
});

describe("valeurs d'une page", () => {
  it("liste chaque valeur, avec sa source, sa zone et l'endroit", () => {
    const result = entitiesOfPage(
      page([entity("a", "800"), entity("b", "900", { source: "gliner", inScope: false, boxes: [] })]),
      "doc-1",
      [],
    );
    expect(result.map((e) => [e.value, e.origin, e.outOfScope, e.boxes.length])).toEqual([
      ["800", "IA", false, 1],
      ["900", "extraction simple", true, 0],
    ]);
  });

  it("fait primer l'instructeur et garde les valeurs rejetées, sans zone", () => {
    const result = entitiesOfPage(page([entity("a", "800"), entity("b", "900")]), "doc-1", [
      element("a", { value: { value: "850" }, origin: "instructor", validation_status: "corrigé" }),
      element("b", { value: { value: "900" }, origin: "instructor", validation_status: "rejeté" }),
    ]);
    expect(result.map((e) => [e.value, e.state, e.boxes.length])).toEqual([
      ["850", "corrigé", 1],
      ["900", "rejeté", 0],
    ]);
  });

  it("montre une valeur ajoutée à la main, sans zone", () => {
    const manual = {
      id: "m",
      kind: "entity",
      definition_name: "caution",
      document_id: "doc-1",
      first_page_number: 1,
      latest_model_version: null,
      retained_version: { origin: "instructor", value: { value: "800" } },
    };
    expect(entitiesOfPage(page([]), "doc-1", [manual]).map((e) => [e.name, e.origin, e.boxes])).toEqual([
      ["caution", "ajoutée à la main", []],
    ]);
    expect(entitiesOfPage(page([]), "doc-2", [manual])).toEqual([]);
  });

  it("montre la zone redessinée sur sa page, à la place de celle du modèle", () => {
    const drawn = { id: "b2", pageId: "p1", xMin: 0.5, yMin: 0.5, xMax: 0.7, yMax: 0.55 };
    const redrawn = entity("a", "800", { validations: [{ status: "corrigé", box: drawn }] });
    const [value] = entitiesOfPage(page([redrawn]), "doc-1", [element("a", { value: { value: "800" }, bounding_box_id: "b2" })]);
    expect([value.zoneCorrected, value.boxes]).toEqual([true, [{ xMin: 0.5, yMin: 0.5, xMax: 0.7, yMax: 0.55 }]]);
    // Sur une autre page, ou après restauration de la version du modèle : la zone du modèle.
    const [elsewhere] = entitiesOfPage({ ...page([redrawn]), id: "p2" }, "doc-1", []);
    const [restored] = entitiesOfPage(page([redrawn]), "doc-1", [element("a", { value: { value: "800" }, bounding_box_id: null })]);
    expect([elsewhere.boxes, restored.boxes, restored.zoneCorrected]).toEqual([[box], [box], false]);
  });

  it("replace une annotation avec sa zone et son passage, sauf si elle est retirée", () => {
    const annotated = (status: string | null) => ({
      id: "m",
      kind: "entity",
      definition_name: "caution",
      document_id: "doc-1",
      first_page_number: 1,
      passage: { char_start: 2, char_end: 5 },
      latest_model_version: null,
      retained_version: { id: "v", origin: "instructor", value: { value: "800" }, bounding_box_id: "z", validation_status: status },
    });
    const drawnPage = { ...page([]), boundingBoxes: [{ id: "z", ...box }] };
    const [kept] = entitiesOfPage(drawnPage, "doc-1", [annotated(null)]);
    expect([kept.manual, kept.boxes, kept.passages]).toEqual([true, [box], [{ start: 2, end: 5 }]]);
    const [withdrawn] = entitiesOfPage(drawnPage, "doc-1", [annotated("rejeté")]);
    expect([withdrawn.state, withdrawn.boxes, withdrawn.passages]).toEqual(["rejeté", [], []]);
  });
});

describe("objets dans la liseuse", () => {
  it("suit l'objet de l'élément après un déplacement, et range par objet", () => {
    const prediction = (id: string, name: string, object: string) => ({ id, kind: "entity", name, value: id, source: "textual", object });
    const page = {
      id: "p1",
      pageNumber: 1,
      predictions: [prediction("a", "lieu", "Infraction 2"), prediction("b", "date", "Infraction 1"), prediction("c", "avocat", "")],
    } as any;
    const moved = {
      id: "e",
      kind: "entity",
      group_name: "Infraction",
      latest_model_version: { prediction_id: "a" },
      retained_version: { value: { value: "a" }, group_object: 1, origin: "instructor" },
    };

    const entities = entitiesOfPage(page, "doc", [moved]);

    expect(entities.map((e) => [e.name, e.object])).toEqual([
      ["avocat", undefined],
      ["date", "Infraction 1"],
      ["lieu", "Infraction 1"],
    ]);
  });
});
