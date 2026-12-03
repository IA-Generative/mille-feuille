import { describe, expect, it } from "vitest";

import type { ChatWindowMessage, ChatWindowSource } from "@/components/ChatWindow.vue";
import type { ExternalSource } from "@/types/knowledge";

import { chatSourcesOf, citableNumbers, linkCitations } from "./chatSources";

const message = (over: Partial<ChatWindowMessage> = {}): ChatWindowMessage => ({ id: "m1", role: "assistant", content: "", ...over });
const documentName = (id: string) => (id === "d1" ? "Contrat.pdf" : undefined);
const dossierSource = (id: string, number?: number | null, over: Partial<ChatWindowSource> = {}): ChatWindowSource => ({
  id, number, excerpt: "extrait", dossierDocumentId: "d1", pages: [{ id: "p1", pageNumber: 3 }, { id: "p2", pageNumber: 4 }], ...over,
});
const externalSource = (sourceId: string, number: number | null): ExternalSource => ({
  number, sourceId, kind: "web", title: "Titre", url: "https://x.test", previewUrl: null, page: null, boxes: [],
  passage: "passage", score: 1, collectionName: "Collection", sourceName: "Source",
});
const summary = (m: ChatWindowMessage) => chatSourcesOf(m, documentName).map((s) => [s.number, s.key]);

describe("chatSourcesOf", () => {
  it("message sans source : liste vide", () => expect(chatSourcesOf(message(), documentName)).toEqual([]));

  it("sources sans numéro : le dossier d'abord, puis l'externe, numérotées à la suite sans heurter un numéro pris", () => {
    const m = message({ sources: [dossierSource("s1"), dossierSource("s2")], externalSources: [externalSource("e1", 1), externalSource("e2", null)] });
    expect(summary(m)).toEqual([[1, "external-e1"], [2, "dossier-s1"], [3, "dossier-s2"], [4, "external-e2"]]);
  });
  it("sources numérotées : triées par numéro", () => {
    const m = message({ sources: [dossierSource("s1", 3)], externalSources: [externalSource("e1", 1)] });
    expect(summary(m)).toEqual([[1, "external-e1"], [3, "dossier-s1"]]);
  });
  it("deux sources de même numéro : toutes deux gardées (pas de dédoublonnage)", () => {
    expect(summary(message({ sources: [dossierSource("a", 1), dossierSource("b", 1)] }))).toEqual([[1, "dossier-a"], [1, "dossier-b"]]);
  });

  it("source du dossier complète : titre du document, pages, zones de la première page seulement", () => {
    const box = (id: string, pageId: string) => ({ id, pageId, xMin: 0, yMin: 0, xMax: 1, yMax: 1 });
    const [source] = chatSourcesOf(message({ sources: [dossierSource("s1", 1, { boundingBoxes: [box("b1", "p1"), box("b2", "p2")] })] }), documentName);
    expect(source).toMatchObject({ title: "Contrat.pdf", pageLabel: "pages 3, 4", passage: "extrait", origin: "dossier" });
    expect(source.boxes).toEqual([{ page: 3, xMin: 0, yMin: 0, xMax: 1, yMax: 1 }]);
    expect(source.dossier).toMatchObject({ documentId: "d1", pageId: "p1" });
  });
  it("une seule page : « page 3 »", () => {
    const [source] = chatSourcesOf(message({ sources: [dossierSource("s1", 1, { pages: [{ id: "p1", pageNumber: 3 }] })] }), documentName);
    expect(source.pageLabel).toBe("page 3");
  });
  it("champs absents : titre de secours, étiquette et passage vides, pas de lien vers la modale, zones sur la page 1", () => {
    const box = { id: "b", pageId: "p9", xMin: 0, yMin: 0, xMax: 1, yMax: 1 };
    const [source] = chatSourcesOf(
      message({ sources: [dossierSource("s1", 2, { dossierDocumentId: null, pages: [], excerpt: null, boundingBoxes: [box] })] }),
      documentName,
    );
    expect(source).toMatchObject({ title: "Document du dossier", pageLabel: "", passage: "", dossier: null });
    expect(source.boxes).toEqual([{ page: 1, xMin: 0, yMin: 0, xMax: 1, yMax: 1 }]);
  });
  it("document inconnu de documentName : titre de secours", () => {
    const [source] = chatSourcesOf(message({ sources: [dossierSource("s1", 1, { dossierDocumentId: "inconnu" })] }), documentName);
    expect(source.title).toBe("Document du dossier");
  });
  it("source externe : « page N », collection comme contexte", () => {
    const [source] = chatSourcesOf(message({ externalSources: [{ ...externalSource("e1", 1), page: 5 }] }), documentName);
    expect(source).toMatchObject({ origin: "external", pageLabel: "page 5", context: "Collection", dossier: null });
  });
});

describe("citableNumbers", () => {
  it("les numéros des sources", () => {
    const sources = chatSourcesOf(message({ sources: [dossierSource("s1", 2), dossierSource("s2", 5)] }), documentName);
    expect(citableNumbers(sources)).toEqual(new Set([2, 5]));
  });
});

describe("linkCitations", () => {
  it("lie les [n] qui sont des sources, laisse les autres", () => {
    expect(linkCitations("a [1] b [9] c [2](http://x) d [1234] [1][2]", new Set([1, 2]))).toBe(
      "a [\\[1\\]](#source-1) b [9] c [2](http://x) d [1234] [\\[1\\]](#source-1)[\\[2\\]](#source-2)",
    );
  });
  it("aucune source : texte inchangé", () => expect(linkCitations("[1] texte", new Set())).toBe("[1] texte"));
  it("texte vide", () => expect(linkCitations("", new Set([1]))).toBe(""));
});