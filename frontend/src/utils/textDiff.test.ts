import { describe, expect, it } from "vitest";

import { diffWords, type DiffPart } from "./textDiff";

const beforeOf = (parts: DiffPart[]) => parts.filter((p) => p.kind !== "added").map((p) => p.text).join("");
const afterOf = (parts: DiffPart[]) => parts.filter((p) => p.kind !== "removed").map((p) => p.text).join("");

describe("diffWords", () => {
  it("texte identique : un seul bloc « same », blancs et retours à la ligne compris", () => {
    expect(diffWords("a\n b", "a\n b")).toEqual([{ kind: "same", text: "a\n b" }]);
  });
  it("deux textes vides : aucune partie", () => {
    expect(diffWords("", "")).toEqual([]);
  });
  it("avant vide : tout est ajouté", () => {
    expect(diffWords("", "a b")).toEqual([{ kind: "added", text: "a b" }]);
  });
  it("après vide : tout est retiré", () => {
    expect(diffWords("a b", "")).toEqual([{ kind: "removed", text: "a b" }]);
  });
  it("un mot remplacé au milieu", () => {
    expect(diffWords("le chat dort", "le chien dort")).toEqual([
      { kind: "same", text: "le " },
      { kind: "removed", text: "chat" },
      { kind: "added", text: "chien" },
      { kind: "same", text: " dort" },
    ]);
  });
  it("textes entièrement différents : seuls les blancs communs restent « same »", () => {
    expect(diffWords("un deux", "trois quatre")).toEqual([
      { kind: "removed", text: "un" },
      { kind: "added", text: "trois" },
      { kind: "same", text: " " },
      { kind: "removed", text: "deux" },
      { kind: "added", text: "quatre" },
    ]);
  });

  it.each([
    ["accents", "Élève très appliqué", "Élève peu appliquée"],
    ["emoji", "super 👍 bravo", "super 🎉 bravo 👍"],
    ["guillemets", 'dit « oui » "non"', "dit « non » 'oui'"],
    ["HTML dans le texte", "<b>gras</b> & co", "<i>gras</i> & co"],
    ["retours à la ligne", "a\r\nb\n\nc", "a\nb\nc"],
  ])("%s : les deux textes se reconstituent à l'identique", (_nom, a, b) => {
    const parts = diffWords(a, b);
    expect(beforeOf(parts)).toBe(a);
    expect(afterOf(parts)).toBe(b);
  });

  it("très long texte (400 mots) : même propriété, et jamais deux parties voisines de même nature", () => {
    const words = (n: number) => Array.from({ length: n }, (_, i) => `mot${i}`).join(" ");
    const a = words(400);
    const b = a.replace("mot200", "autre");
    const parts = diffWords(a, b);
    expect(beforeOf(parts)).toBe(a);
    expect(afterOf(parts)).toBe(b);
    expect(parts.every((p, i) => i === 0 || p.kind !== parts[i - 1].kind)).toBe(true);
  });
});