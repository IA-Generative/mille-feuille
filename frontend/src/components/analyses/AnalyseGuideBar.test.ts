import { render, screen } from "@testing-library/vue";
import { describe, expect, it, vi } from "vitest";

import AnalyseGuideBar from "@/components/analyses/AnalyseGuideBar.vue";
import type { AnalyseSection } from "@/pages/analyse/analyseGroups";
import { button, click } from "@/test/listEditor";
import { mountWithDsfr } from "@/test/mount";

const STEPS: AnalyseSection[] = [
  {
    title: "Classification",
    hint: "Comment reconnaître les pièces ?",
    checks: [{ label: "La méthode est-elle insérée ?" }, { label: "Les labels existent-ils ?", optional: true }],
    routeName: "a",
  },
  { title: "Agents", hint: "Quelles analyses mener ?", routeName: "b" },
  { title: "Sources", hint: "D'où viennent les fichiers ?", routeName: "c" },
];

const setup = (current = 0, props: Record<string, unknown> = {}) =>
  render(AnalyseGuideBar, { props: { steps: STEPS, current, ...props } });

const items = () => screen.queryAllByRole("listitem").map((li) => li.textContent!.replace(/\s+/g, " ").trim());

describe("AnalyseGuideBar : checks ou hint", () => {
  it("avec checks : la liste, sans le hint, et seuls les optionnels sont signalés", () => {
    setup(0);
    expect(items()).toEqual(["La méthode est-elle insérée ?", "(Optionnel) Les labels existent-ils ?"]);
    expect(screen.queryByText(STEPS[0].hint)).toBeNull();
  });

  it("sans checks : le hint, sans liste", () => {
    setup(1);
    expect(screen.getByText(STEPS[1].hint)).toBeTruthy();
    expect(screen.queryByRole("list")).toBeNull();
  });

  // Règle actuelle : seule la présence de `checks` compte. Un tableau vide n'affiche ni contrôle ni hint.
  it("checks vide : liste vide et pas de hint", () => {
    setup(0, { steps: [{ ...STEPS[0], checks: [] }] });
    expect(items()).toEqual([]);
    expect(screen.queryByText(STEPS[0].hint)).toBeNull();
  });

  it("étape inexistante : rien n'est rendu", () => {
    setup(9);
    expect(screen.queryByRole("region")).toBeNull();
  });
});

describe("AnalyseGuideBar : accessibilité", () => {
  // Pas render() ici : Testing Library déplace le DOM après le montage, ce qui fait perdre le focus pris dans onMounted.
  it("région nommée qui reçoit le focus à l'ouverture", () => {
    const wrapper = mountWithDsfr(AnalyseGuideBar, { props: { steps: STEPS, current: 0 }, attachTo: document.body });
    expect(document.activeElement).toBe(screen.getByRole("region", { name: "Assistant pas à pas" }));
    wrapper.unmount();
  });

  it("annonce l'étape, et la nouvelle à chaque changement", async () => {
    const { rerender } = setup(0);
    expect(screen.getByRole("status").textContent).toBe("Étape 1 sur 3 : Classification");
    await rerender({ current: 1 });
    expect(screen.getByRole("status").textContent).toBe("Étape 2 sur 3 : Agents");
  });

  it("« Précédent » vers la première étape déplace le focus sur « Suivant »", async () => {
    const view = setup(1, { onGo: (current: number) => view.rerender({ current }) });
    await click("Précédent");
    await vi.waitFor(() => expect(document.activeElement).toBe(button("Suivant")));
    expect(screen.queryByRole("button", { name: "Précédent" })).toBeNull();
  });

  it("« Précédent » vers une autre étape ne force pas le focus", async () => {
    const { emitted } = setup(2);
    await click("Précédent");
    expect(emitted().go).toEqual([[1]]);
    expect(document.activeElement).not.toBe(button("Terminer"));
  });
});

describe("AnalyseGuideBar : navigation", () => {
  it("« Suivant » émet l'étape suivante", async () => {
    const { emitted } = setup(0);
    await click("Suivant");
    expect(emitted().go).toEqual([[1]]);
  });

  it.each([
    ["Terminer", 2],
    ["Quitter l'assistant", 0],
  ])("« %s » quitte l'assistant", async (name, current) => {
    const { emitted } = setup(current);
    await click(name);
    expect(emitted().quit).toHaveLength(1);
    expect(emitted().go).toBeUndefined();
  });
});