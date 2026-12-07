import { render } from "@testing-library/vue";
import { describe, expect, it } from "vitest";

import MarkdownText from "./MarkdownText.vue";

const html = (content: string) => render(MarkdownText, { props: { content } }).container;

describe("MarkdownText : sécurité", () => {
  it.each([
    ["gestionnaire d'événement", '<img src="x" onerror="alert(1)">', "[onerror]"],
    ["balise script", "<script>alert(1)</script>", "script"],
    ["iframe", '<iframe src="https://exemple.test"></iframe>', "iframe"],
    ["SVG piégé", "<svg onload=alert(1)></svg>", "[onload]"],
    ["lien javascript: en Markdown", "[clic](javascript:alert(1))", 'a[href^="javascript:"]'],
    ["lien javascript: en HTML", '<a href="JaVaScRiPt:alert(1)">clic</a>', 'a[href*=":alert"]'],
    ["formulaire", '<form action="https://exemple.test"><button>OK</button></form>', "form"],
    ["feuille de style", "<style>body{display:none}</style>", "style"],
    ["style en ligne", '<div style="position:fixed">x</div>', "div div[style]"],
  ])("neutralise : %s", (_cas, content, selector) => {
    expect(html(content).querySelector(selector)).toBeNull();
  });

  it("conserve la mise en forme Markdown", () => {
    const rendered = html("# Titre\n\n**gras** et `code`\n\n- puce\n\n[site](https://exemple.test)\n\n| a |\n|---|\n| 1 |");
    for (const tag of ["h1", "strong", "code", "li", 'a[href="https://exemple.test"]', "table"]) {
      expect(rendered.querySelector(tag), tag).not.toBeNull();
    }
  });

  it("n'affiche rien pour un contenu vide", () => {
    expect(html("").textContent).toBe("");
  });
});