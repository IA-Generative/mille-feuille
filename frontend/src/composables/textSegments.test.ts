import { describe, expect, it } from "vitest";

import { segments } from "./textSegments";

const shown = (content: string, ranges: Parameters<typeof segments>[1]) =>
  segments(content, ranges).map((s) => [s.text, s.indexes, s.starts]);

describe("découpage du texte en passages", () => {
  it("tombe juste avec les accents, les sauts de ligne et les caractères hors du plan de base", () => {
    expect(shown("é 😀\nloyer : 800", [{ start: 4, end: 9, index: 0 }])).toEqual([
      ["é 😀\n", [], []],
      ["loyer", [0], [0]],
      [" : 800", [], []],
    ]);
  });

  it("garde identifiables deux passages qui se chevauchent, sans dupliquer de texte", () => {
    const result = segments("abcdef", [
      { start: 0, end: 4, index: 0 },
      { start: 2, end: 6, index: 1 },
    ]);
    expect(result.map((s) => [s.text, s.indexes])).toEqual([
      ["ab", [0]],
      ["cd", [0, 1]],
      ["ef", [1]],
    ]);
    expect(result.map((s) => s.text).join("")).toBe("abcdef");
  });

  it("ignore un intervalle hors du texte", () => {
    expect(shown("abc", [{ start: 2, end: 9, index: 0 }, { start: -1, end: 1, index: 1 }])).toEqual([["abc", [], []]]);
  });
});
