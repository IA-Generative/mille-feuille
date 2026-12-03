import { describe, expect, it } from "vitest";

import {
  toAnalyseCollection,
  toExternalSource,
  toKnowledgeCollection,
  toKnowledgeSource,
  type AnalyseCollectionOut,
  type ExternalSourceOut,
  type KnowledgeCollectionOut,
  type KnowledgeSourceOut,
} from "./knowledgeMapping";

const sourceOut: KnowledgeSourceOut = {
  id: "s1", name: "Légifrance", url: "https://kb.test", auth_mode: "token_exchange", audience: "kb",
  visibility: "groups", owner_name: "Léa", owned_by_me: true, created_at: "2026-01-15T10:00:00Z",
};
const collectionOut: KnowledgeCollectionOut = {
  id: "c1", name: "Codes", description: "Les codes en vigueur", document_count: 12, url: "https://kb.test/c1", preview_url: "https://kb.test/c1/preview",
};
const analyseCollectionOut: AnalyseCollectionOut = {
  source_id: "s1", collection_id: "c1", name: "Codes", source_name: "Légifrance", status: "available",
};
const externalOut: ExternalSourceOut = {
  number: 2, source_id: "s1", kind: "document", title: "Code civil", url: "https://kb.test/d1", preview_url: "https://kb.test/d1/p",
  page: 4, boxes: [{ page: 4, x_min: 0.1, y_min: 0.2, x_max: 0.3, y_max: 0.4 }], passage: "Article 1", score: 0.87,
  collection_name: "Codes", source_name: "Légifrance",
};

describe("toKnowledgeSource", () => {
  it("snake_case → camelCase", () => {
    expect(toKnowledgeSource(sourceOut)).toEqual({
      id: "s1", name: "Légifrance", url: "https://kb.test", authMode: "token_exchange", audience: "kb",
      visibility: "groups", ownerName: "Léa", ownedByMe: true, createdAt: "2026-01-15T10:00:00Z",
    });
  });
  it("audience nulle : conservée à null", () => {
    expect(toKnowledgeSource({ ...sourceOut, audience: null }).audience).toBeNull();
  });
  it("la personne n'est pas propriétaire : false conservé, pas écrasé par une valeur par défaut", () => {
    expect(toKnowledgeSource({ ...sourceOut, owned_by_me: false }).ownedByMe).toBe(false);
  });
  it("accents, emoji et HTML dans les textes : inchangés", () => {
    expect(toKnowledgeSource({ ...sourceOut, name: "Légi 👍", owner_name: "<b>Zoé</b>" })).toMatchObject({
      name: "Légi 👍", ownerName: "<b>Zoé</b>",
    });
  });
});

describe("toKnowledgeCollection", () => {
  it("snake_case → camelCase", () => {
    expect(toKnowledgeCollection(collectionOut)).toEqual({
      id: "c1", name: "Codes", description: "Les codes en vigueur", documentCount: 12, url: "https://kb.test/c1", previewUrl: "https://kb.test/c1/preview",
    });
  });
  it("description nulle ou absente : chaîne vide", () => {
    expect(toKnowledgeCollection({ ...collectionOut, description: null as unknown as string }).description).toBe("");
    const { description: _description, ...sansDescription } = collectionOut;
    expect(toKnowledgeCollection(sansDescription as KnowledgeCollectionOut).description).toBe("");
  });
  it("description vide : reste vide", () => {
    expect(toKnowledgeCollection({ ...collectionOut, description: "" }).description).toBe("");
  });
  it("url et aperçu nuls : conservés à null", () => {
    expect(toKnowledgeCollection({ ...collectionOut, url: null, preview_url: null })).toMatchObject({ url: null, previewUrl: null });
  });
  it("aucun document : 0 conservé", () => {
    expect(toKnowledgeCollection({ ...collectionOut, document_count: 0 }).documentCount).toBe(0);
  });
});

describe("toAnalyseCollection", () => {
  it("snake_case → camelCase", () => {
    expect(toAnalyseCollection(analyseCollectionOut)).toEqual({
      sourceId: "s1", collectionId: "c1", name: "Codes", sourceName: "Légifrance", status: "available",
    });
  });
  it.each(["available", "not_found", "forbidden", "source_unavailable"] as const)("le statut « %s » passe tel quel", (status) => {
    expect(toAnalyseCollection({ ...analyseCollectionOut, status }).status).toBe(status);
  });
});

describe("toExternalSource", () => {
  it("snake_case → camelCase, zones comprises (x_min → xMin)", () => {
    expect(toExternalSource(externalOut)).toEqual({
      number: 2, sourceId: "s1", kind: "document", title: "Code civil", url: "https://kb.test/d1", previewUrl: "https://kb.test/d1/p",
      page: 4, boxes: [{ page: 4, xMin: 0.1, yMin: 0.2, xMax: 0.3, yMax: 0.4 }], passage: "Article 1", score: 0.87,
      collectionName: "Codes", sourceName: "Légifrance",
    });
  });
  it("numéro absent ou nul : null (message d'avant la numérotation)", () => {
    expect(toExternalSource({ ...externalOut, number: null }).number).toBeNull();
    const { number: _number, ...sansNumero } = externalOut;
    expect(toExternalSource(sansNumero as ExternalSourceOut).number).toBeNull();
  });
  it("le numéro 0 est conservé, il n'est pas confondu avec « absent »", () => {
    expect(toExternalSource({ ...externalOut, number: 0 }).number).toBe(0);
  });
  it("aucune zone : tableau vide", () => {
    expect(toExternalSource({ ...externalOut, boxes: [] }).boxes).toEqual([]);
  });
  it("plusieurs zones : l'ordre est conservé", () => {
    const boxes = [
      { page: 1, x_min: 0, y_min: 0, x_max: 1, y_max: 1 },
      { page: 2, x_min: 0.5, y_min: 0.5, x_max: 0.6, y_max: 0.6 },
    ];
    expect(toExternalSource({ ...externalOut, boxes }).boxes.map((b) => b.page)).toEqual([1, 2]);
  });
  it("page web : page, aperçu nuls et type conservés", () => {
    expect(toExternalSource({ ...externalOut, kind: "web", page: null, preview_url: null })).toMatchObject({
      kind: "web", page: null, previewUrl: null,
    });
  });
  it("passage avec accents, emoji, guillemets, retours à la ligne et HTML : inchangé", () => {
    const passage = 'Élève 👍 « oui »\n"non" <script>x</script>';
    expect(toExternalSource({ ...externalOut, passage }).passage).toBe(passage);
  });
  it("passage vide ou très long : inchangé", () => {
    expect(toExternalSource({ ...externalOut, passage: "" }).passage).toBe("");
    const long = "mot ".repeat(50_000);
    expect(toExternalSource({ ...externalOut, passage: long }).passage).toBe(long);
  });
});
