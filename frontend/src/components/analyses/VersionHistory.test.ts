import { fireEvent, render, screen } from "@testing-library/vue";
import { describe, expect, it } from "vitest";

import VersionHistory from "@/components/analyses/VersionHistory.vue";
import { buttonNames, duplicates } from "@/test/listEditor";

const VERSIONS = [
  { id: "v2", content: "Deuxième", createdAt: "2026-01-15T10:00:00Z" },
  { id: "v1", content: "**Première**", createdAt: "2026-01-10T08:30:00Z" },
];

const setup = (props: Record<string, unknown> = {}) =>
  render(VersionHistory, { props: { versions: VERSIONS, formatContent: (c: unknown) => String(c), ...props } });

const restoreButtons = () => screen.queryAllByRole("button", { name: "Restaurer" });

describe("VersionHistory", () => {
  it("liste vide : rien n'est affiché", () => {
    setup({ versions: [] });
    expect(screen.queryByRole("button")).toBeNull();
  });

  it("l'en-tête compte les versions et pilote aria-expanded", async () => {
    setup();
    const header = screen.getByRole("button", { name: "Historique des versions (2)" });
    // DsfrAccordion (vue-dsfr 9.2.1) ne pose aria-expanded qu'après le premier clic.
    expect(header.getAttribute("aria-expanded")).not.toBe("true");
    expect(document.getElementById(header.getAttribute("aria-controls")!)).not.toBeNull();
    await fireEvent.click(header);
    expect(header.getAttribute("aria-expanded")).toBe("true");
    await fireEvent.click(header);
    expect(header.getAttribute("aria-expanded")).toBe("false");
  });

  it("conserve l'ordre reçu (le composant ne trie pas) et date chaque version", () => {
    setup();
    const [first, second] = screen.getAllByRole("listitem").map((li) => li.textContent);
    expect(first).toContain("15 janv. 2026, 10:00");
    expect(first).toContain("Deuxième");
    expect(second).toContain("10 janv. 2026, 08:30");
    expect(second).toContain("**Première**"); // texte brut sans `markdown`
  });

  it("rend le Markdown quand demandé", () => {
    setup({ markdown: true });
    expect(screen.getByText("Première").tagName).toBe("STRONG");
  });

  it("« Restaurer » émet l'identifiant de la ligne", async () => {
    const { emitted } = setup();
    await fireEvent.click(restoreButtons()[1]);
    expect(emitted().restore).toEqual([["v1"]]);
  });

  it("lecture seule : pas de « Restaurer »", () => {
    setup({ readonly: true });
    expect(restoreButtons()).toHaveLength(0);
  });

  // Défaut connu : tous les boutons s'appellent « Restaurer », sans la date de leur version.
  it.fails("chaque bouton « Restaurer » a un nom distinct", () => {
    setup();
    expect(duplicates(buttonNames())).toEqual([]);
  });
});