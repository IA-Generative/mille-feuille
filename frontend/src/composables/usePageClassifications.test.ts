import { describe, expect, it } from "vitest";

import { labelsByPage } from "./usePageClassifications";

const pages = [
  {
    id: "p1",
    pageNumber: 1,
    content: "",
    hasScreenshot: false,
    predictions: [
      { id: "texte-1", source: "textual" },
      { id: "image-1", source: "visual" },
    ],
  },
];

const element = (id: string, version: Record<string, unknown>, extra: Record<string, unknown> = {}) => ({
  id,
  kind: "classification",
  document_id: "doc-1",
  first_page_number: 1,
  latest_model_version: { prediction_id: "texte-1" },
  retained_version: { value: { label: "Contrat" }, confidence: 0.9, origin: "model", validation_status: null, ...version },
  ...extra,
});

describe("classification par page", () => {
  it("distingue le texte de l'image", () => {
    const labels = labelsByPage(
      [element("a", {}), element("b", { value: { label: "Bail" } }, { latest_model_version: { prediction_id: "image-1" } })],
      "doc-1",
      pages,
    );
    expect(labels.get(1)!.map((l) => [l.label, l.method, l.state])).toEqual([
      ["Contrat", "texte", "modèle"],
      ["Bail", "image", "modèle"],
    ]);
  });

  it("fait primer l'instructeur et garde les labels rejetés comme tels", () => {
    const labels = labelsByPage(
      [
        element("a", { value: { label: "Avenant" }, origin: "instructor", validation_status: "corrigé" }),
        element("b", { origin: "instructor", validation_status: "rejeté" }),
        element("c", { validation_status: "validé", origin: "instructor" }),
      ],
      "doc-1",
      pages,
    );
    expect(labels.get(1)!.map((l) => [l.label, l.state, l.confidence, l.method])).toEqual([
      ["Avenant", "corrigé", undefined, undefined],
      ["Contrat", "rejeté", 0.9, "texte"],
      ["Contrat", "validé", 0.9, "texte"],
    ]);
  });

  it("reconnaît un label ajouté à la main", () => {
    const manual = element("m", { value: { label: "Annexe" }, origin: "instructor", confidence: null }, { latest_model_version: null });
    const [label] = labelsByPage([manual], "doc-1", pages).get(1)!;
    expect([label.manual, label.state, label.method]).toEqual([true, "modèle", undefined]);
  });

  it("ignore les autres documents et les entités", () => {
    const others = [element("a", {}, { document_id: "doc-2" }), element("b", {}, { kind: "entity" })];
    expect(labelsByPage(others, "doc-1", pages).size).toBe(0);
  });
});
