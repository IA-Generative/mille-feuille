import { fireEvent, render, screen } from "@testing-library/vue";
import { describe, expect, it } from "vitest";

import PaginationBar from "@/components/PaginationBar.vue";

function setup(props: Record<string, unknown> = {}) {
  const view = render(PaginationBar, {
    props: {
      total: 23,
      pageIndex: 0,
      pageSize: 10,
      "onUpdate:pageIndex": (pageIndex: number) => view.rerender({ pageIndex }),
      "onUpdate:pageSize": (pageSize: number) => view.rerender({ pageSize }),
      ...props,
    },
  });
  return view;
}

const link = (name: string) => screen.getByRole("link", { name });
const current = () => screen.getAllByRole("link").filter((a) => a.getAttribute("aria-current") === "page");

describe("PaginationBar : affichage", () => {
  it("rien tant que la liste tient dans la plus petite page", () => {
    const { container } = setup({ total: 5 });
    expect(container.textContent!.trim()).toBe("");
  });

  it("une seule page : résumé et choix de taille, sans navigation", () => {
    setup({ total: 8 });
    expect(screen.getByText("1–8 sur 8")).toBeTruthy();
    expect(screen.getByRole("combobox", { name: "Par page" })).toBeTruthy();
    expect(screen.queryByRole("navigation")).toBeNull();
  });

  it("utilise le libellé fourni", () => {
    setup({ label: "Outils par page" });
    expect(screen.getByRole("combobox", { name: "Outils par page" })).toBeTruthy();
  });
});

describe("PaginationBar : pages", () => {
  it("première page : courante signalée, retour désactivé", () => {
    setup();
    expect(screen.getByRole("navigation", { name: "Pagination" })).toBeTruthy();
    expect(current().map((a) => a.textContent)).toEqual(["1"]);
    expect(link("Première page").getAttribute("aria-disabled")).toBe("true");
    expect(link("Page précédente").getAttribute("aria-disabled")).toBe("true");
    expect(link("Page suivante").getAttribute("aria-disabled")).not.toBe("true");
  });

  it("dernière page : bornes du résumé, avance désactivée", () => {
    setup({ pageIndex: 2 });
    expect(screen.getByText("21–23 sur 23")).toBeTruthy();
    expect(current().map((a) => a.textContent)).toEqual(["3"]);
    expect(link("Page suivante").getAttribute("aria-disabled")).toBe("true");
    expect(link("Dernière page").getAttribute("aria-disabled")).toBe("true");
  });

  it("changer de page met à jour le résumé et aria-current", async () => {
    const { emitted } = setup();
    await fireEvent.click(link("Page suivante"));
    expect(emitted()["update:pageIndex"]).toEqual([[1]]);
    expect(screen.getByText("11–20 sur 23")).toBeTruthy();
    expect(current().map((a) => a.textContent)).toEqual(["2"]);
  });

  // jsdom ne transforme pas Entrée en clic : on vérifie ce qui rend le clavier possible (liens avec href, focusables).
  it("tous les liens restent dans l'ordre de tabulation", () => {
    setup();
    for (const a of screen.getAllByRole("link")) {
      expect(a.getAttribute("href")).toBe("#");
      a.focus();
      expect(document.activeElement).toBe(a);
    }
  });

  it("changer la taille revient à la première page", async () => {
    const { emitted } = setup({ pageIndex: 2 });
    await fireEvent.update(screen.getByRole("combobox", { name: "Par page" }), "20");
    expect(emitted()["update:pageSize"]).toEqual([[20]]);
    expect(emitted()["update:pageIndex"]).toEqual([[0]]);
    expect(screen.getByText("1–20 sur 23")).toBeTruthy();
  });
});