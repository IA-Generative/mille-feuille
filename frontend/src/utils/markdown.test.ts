import { describe, expect, it } from "vitest";

import { renderMarkdown } from "./markdown";

const dom = (html: string) => {
  const root = document.createElement("div");
  root.innerHTML = html;
  return root;
};

/** Le HTML produit ne contient rien d'exécutable : aucun élément actif, aucun attribut on*. */
function expectInert(html: string) {
  const root = dom(html);
  expect(root.querySelector("script, iframe, img, svg, object, embed, style, form")).toBeNull();
  for (const el of root.querySelectorAll("*")) {
    for (const name of el.getAttributeNames()) expect(name.startsWith("on"), `${el.tagName} ${name}`).toBe(false);
  }
  for (const a of root.querySelectorAll("a")) {
    expect(a.getAttribute("href")).toMatch(/^https?:\/\//);
    expect(a.getAttribute("rel")).toContain("noopener");
  }
}

describe("renderMarkdown : injection de HTML", () => {
  it.each([
    ["balise script", "<script>alert(1)</script>"],
    ["attribut on* sur une image", '<img src=x onerror="alert(1)">'],
    ["svg onload", "<svg onload=alert(1)>"],
    ["iframe", '<iframe src="https://evil.test"></iframe>'],
    ["lien javascript:", "[clic](javascript:alert(1))"],
    ["sortie de l'attribut href", '[x](https://a.com" onmouseover="alert(1))'],
    ["HTML dans un titre", "# <img src=x onerror=alert(1)>"],
    ["HTML dans une liste", "- <b onclick=alert(1)>x</b>"],
    ["HTML dans du gras", "**<script>x</script>**"],
    ["HTML dans un bloc de code", "```\n<script>alert(1)</script>\n```"],
  ])("%s : le résultat est inerte", (_nom, md) => {
    expectInert(renderMarkdown(md));
  });

  it("le HTML est échappé, pas supprimé : le texte reste lisible", () => {
    expect(renderMarkdown("<script>alert(1)</script>")).toBe("<p>&lt;script&gt;alert(1)&lt;/script&gt;</p>");
  });
  it("un lien javascript: n'est jamais transformé en lien", () => {
    expect(renderMarkdown("[x](javascript:alert(1))")).toBe("<p>[x](javascript:alert(1))</p>");
  });
  it("un lien http(s) devient un lien sûr, & échappé dans l'URL", () => {
    expect(renderMarkdown("[x](https://a.com/?a=1&b=2)")).toBe(
      '<p><a href="https://a.com/?a=1&amp;b=2" target="_blank" rel="noopener noreferrer">x</a></p>',
    );
  });
});

describe("renderMarkdown : rendu", () => {
  it("vide : rien", () => expect(renderMarkdown("")).toBe(""));
  it.each([1, 2, 6])("titre de niveau %i", (n) => {
    expect(renderMarkdown(`${"#".repeat(n)} Titre`)).toBe(`<h${n}>Titre</h${n}>`);
  });
  it("sept # ne font pas un titre", () => expect(renderMarkdown("####### x")).toBe("<p>####### x</p>"));
  it("liste avec - et *, fermée par une ligne vide", () => {
    expect(renderMarkdown("- a\n* b\n\ntexte")).toBe("<ul>\n<li>a</li>\n<li>b</li>\n</ul>\n<p>texte</p>");
  });
  it("gras, code en ligne, séparateur", () => {
    expect(renderMarkdown("**gras** et `code`")).toBe("<p><strong>gras</strong> et <code>code</code></p>");
    expect(renderMarkdown("---")).toBe("<hr />");
  });
  it("retours chariot Windows (CRLF) acceptés", () => {
    expect(renderMarkdown("# T\r\n\r\n- a\r\n- b")).toBe("<h1>T</h1>\n<ul>\n<li>a</li>\n<li>b</li>\n</ul>");
  });
  it("bloc de code non fermé : fermé à la fin, contenu échappé", () => {
    expect(renderMarkdown("```\n<b>x")).toBe("<pre><code>&lt;b&gt;x</code></pre>");
  });
  it("accents et emoji passent tels quels", () => expect(renderMarkdown("Élève 👍")).toBe("<p>Élève 👍</p>"));
  it("très long : 2 000 lignes, 2 000 paragraphes", () => {
    const html = renderMarkdown(Array.from({ length: 2000 }, (_, i) => `ligne ${i}`).join("\n"));
    expect(html.split("\n")).toHaveLength(2000);
  });

  // Défaut connu : le gras est appliqué aussi dans le code en ligne (`**x**` donne <code><strong>x</strong></code>).
  it.fails("ne met pas en forme le contenu d'un code en ligne", () => {
    expect(renderMarkdown("`**x**`")).toBe("<p><code>**x**</code></p>");
  });
});