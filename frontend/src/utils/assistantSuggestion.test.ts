import { describe, expect, it } from "vitest";

import { parseAssistantSuggestion, parseMessageMarkers } from "./assistantSuggestion";

const NONE = { question: null, proposals: null, agent: null };

describe("parseMessageMarkers", () => {
  it.each(["", "Réponse simple", "Réponse\n\nsur deux lignes"])("sans marqueur (%j) : texte intact", (text) => {
    expect(parseMessageMarkers(text)).toEqual({ text, ...NONE });
  });
  it("question encodée : décodée, accents et ponctuation inclus", () => {
    expect(parseMessageMarkers("Rép\n<!--assistant-suggestion:Quel%20d%C3%A9lai%20%3F-->")).toEqual({
      text: "Rép", ...NONE, question: "Quel délai ?",
    });
  });
  it("les trois marqueurs ensemble, dans n'importe quel ordre", () => {
    const content =
      "Rép\n<!--agent:Juriste-->\n<!--analysis-proposals:an1:p1,p2-->\n<!--assistant-suggestion:Quel%20d%C3%A9lai%20%3F-->";
    expect(parseMessageMarkers(content)).toEqual({
      text: "Rép",
      question: "Quel délai ?",
      proposals: { analysisId: "an1", proposalIds: ["p1", "p2"] },
      agent: "Juriste",
    });
  });
  it("blancs et retours à la ligne après le marqueur : acceptés", () => {
    expect(parseMessageMarkers("Rép<!--agent:A-->  \n\n").agent).toBe("A");
  });
  it("marqueur au milieu du texte : ignoré, texte intact", () => {
    const text = "a <!--assistant-suggestion:x--> b";
    expect(parseMessageMarkers(text)).toEqual({ text, ...NONE });
  });
  it("encodage invalide : marqueur retiré, valeur nulle", () => {
    expect(parseMessageMarkers("t<!--assistant-suggestion:%E0%A4%A-->")).toEqual({ text: "t", ...NONE });
  });
  it.each([
    ["liste d'identifiants vide", "t<!--analysis-proposals:an1:-->"],
    ["analyse vide", "t<!--analysis-proposals::p1-->"],
  ])("propositions invalides (%s) : marqueur retiré, aucune proposition", (_nom, content) => {
    expect(parseMessageMarkers(content)).toEqual({ text: "t", ...NONE });
  });
  it("identifiants vides ignorés", () => {
    expect(parseMessageMarkers("t<!--analysis-proposals:an1:a,,b-->").proposals?.proposalIds).toEqual(["a", "b"]);
  });
});

describe("parseAssistantSuggestion", () => {
  it("ne garde que le texte et la question", () => {
    expect(parseAssistantSuggestion("Rép<!--agent:A--><!--assistant-suggestion:Q-->")).toEqual({ text: "Rép", question: "Q" });
  });
  it("aucune suggestion valable : question nulle", () => {
    expect(parseAssistantSuggestion("Rép<!--assistant-suggestion:-->")).toEqual({ text: "Rép", question: null });
  });
});