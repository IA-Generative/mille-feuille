import { describe, expect, it } from "vitest";

import { matchesSearch, normalizeSearch } from "./toolSearch";

describe("normalizeSearch", () => {
  it("minuscules, sans accents", () => expect(normalizeSearch("Légifrance")).toBe("legifrance"));
  it("chaîne vide", () => expect(normalizeSearch("")).toBe(""));
  it("emoji et ponctuation conservés", () => expect(normalizeSearch("Été 👍 (x)")).toBe("ete 👍 (x)"));
});

describe("matchesSearch", () => {
  it("« legifrance » trouve « Légifrance »", () => expect(matchesSearch("legifrance", "Légifrance")).toBe(true));
  it.each(["", "   "])("recherche vide (%j) : correspond à tout, même à un texte vide", (query) => {
    expect(matchesSearch(query, "x")).toBe(true);
    expect(matchesSearch(query, "")).toBe(true);
  });
  it("recherche non vide sur un texte vide : pas de correspondance", () => expect(matchesSearch("x", "")).toBe(false));
  it("la recherche est rognée", () => expect(matchesSearch("  loi ", "Code de la loi")).toBe(true));
  it("« . » n'est pas un joker : ce n'est pas une expression régulière", () => {
    expect(matchesSearch("a.c", "abc")).toBe(false);
    expect(matchesSearch("(", "f(x)")).toBe(true);
  });

  // Défaut connu : « œ » ne se décompose pas en Unicode, « coeur » ne trouve pas « Cœur ».
  it.fails("« coeur » trouve « Cœur »", () => expect(matchesSearch("coeur", "Cœur")).toBe(true));
});