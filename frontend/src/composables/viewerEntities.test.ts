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
      ["800", "modèle de langage", false, 1],
      ["900", "GLiNER", true, 0],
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
});
