import { describe, expect, it } from "vitest";

import { highlightExcerpt } from "./highlightExcerpt";

const rebuilt = (content: string, excerpt: string | null | undefined) =>
  highlightExcerpt(content, excerpt).map((s) => s.text).join("");

describe("highlightExcerpt", () => {
  it.each([null, undefined, "", "   ", "...", " … "])("extrait vide ou réduit à des ellipses (%j) : aucun surlignage", (excerpt) => {
    expect(highlightExcerpt("Bonjour", excerpt)).toEqual([{ text: "Bonjour", highlighted: false }]);
  });
  it("texte vide : un seul segment, non surligné", () => {
    expect(highlightExcerpt("", "abc")).toEqual([{ text: "", highlighted: false }]);
  });
  it("extrait identique au texte : un seul segment surligné", () => {
    expect(highlightExcerpt("Bonjour tout le monde", "Bonjour tout le monde")).toEqual([
      { text: "Bonjour tout le monde", highlighted: true },
    ]);
  });
  it("extrait en début de texte : pas de segment vide avant", () => {
    expect(highlightExcerpt("Bonjour tout le monde", "bonjour tout")).toEqual([
      { text: "Bonjour tout", highlighted: true },
      { text: " le monde", highlighted: false },
    ]);
  });
  it("extrait en fin de texte : pas de segment vide après, insensible à la casse", () => {
    expect(highlightExcerpt("Bonjour tout le monde", "le MONDE")).toEqual([
      { text: "Bonjour tout ", highlighted: false },
      { text: "le monde", highlighted: true },
    ]);
  });
  it("extrait absent du texte : aucun surlignage", () => {
    expect(highlightExcerpt("abc def", "zzz")).toEqual([{ text: "abc def", highlighted: false }]);
  });
  it("extrait de moins de 3 caractères : ignoré", () => {
    expect(highlightExcerpt("abc", "ab")).toEqual([{ text: "abc", highlighted: false }]);
  });
  it("ellipses retirées, blancs de l'extrait tolérés face aux sauts de ligne du texte", () => {
    expect(highlightExcerpt("a\nb  c d", "... a b c ...")).toEqual([
      { text: "a\nb  c", highlighted: true },
      { text: " d", highlighted: false },
    ]);
  });
  it("repli sur le plus long fragment entre ellipses", () => {
    expect(highlightExcerpt("xx milieu de phrase yy", "début inconnu ... milieu de phrase ... fin inconnue")).toEqual([
      { text: "xx ", highlighted: false },
      { text: "milieu de phrase", highlighted: true },
      { text: " yy", highlighted: false },
    ]);
  });
  it("caractères spéciaux d'expression régulière pris au pied de la lettre", () => {
    expect(highlightExcerpt("calcul (a+b)*c fait", "(a+b)*c")[1]).toEqual({ text: "(a+b)*c", highlighted: true });
  });
  it("accents et majuscules accentuées", () => {
    expect(highlightExcerpt("L'ÉTÉ dernier", "été")[1]).toEqual({ text: "ÉTÉ", highlighted: true });
  });
  it.each([
    ["HTML", "<b>gras</b> & co", "<b>gras</b>"],
    ["emoji", "super 👍 bravo", "👍 bravo"],
    ["guillemets", 'il dit « "oui" »', '"oui"'],
  ])("%s : le texte n'est jamais modifié (c'est au composant d'échapper)", (_nom, content, excerpt) => {
    expect(rebuilt(content, excerpt)).toBe(content);
  });
  it("très long texte (200 000 caractères) : extrait trouvé à la fin", () => {
    const content = "mot ".repeat(50_000) + "cible finale";
    const segments = highlightExcerpt(content, "cible finale");
    expect(segments.at(-1)).toEqual({ text: "cible finale", highlighted: true });
    expect(segments.map((s) => s.text).join("")).toBe(content);
  });
});