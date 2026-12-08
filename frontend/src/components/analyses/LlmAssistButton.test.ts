import { render, screen } from "@testing-library/vue";
import { beforeEach, describe, expect, it } from "vitest";

import LlmAssistButton from "@/components/analyses/LlmAssistButton.vue";
import { useModels } from "@/composables/useModels";
import { button, click } from "@/test/listEditor";
import { mockApi } from "@/test/mockApi";

const HINT = "Saisissez au moins trois mots.";

beforeEach(() => {
  mockApi.get("/api/models", { models: [] }); // sélecteur de modèle
  useModels().assistModel.value = ""; // état de module partagé entre les tests
});

const setup = (props: Record<string, unknown> = {}) => render(LlmAssistButton, { props });

describe("LlmAssistButton : état actif", () => {
  it("s'appelle « Aide IA » par défaut et émet null en mode « Auto »", async () => {
    const { emitted } = setup();
    expect(button("Aide IA").disabled).toBe(false);
    await click("Aide IA");
    expect(emitted().click).toEqual([[null]]);
  });

  it("émet le modèle choisi", async () => {
    useModels().assistModel.value = "modele-a";
    const { emitted } = setup();
    await click("Aide IA");
    expect(emitted().click).toEqual([["modele-a"]]);
  });

  it("en mode compact : même nom accessible, infobulle, pas de sélecteur", () => {
    setup({ compact: true, label: "Suggérer une définition" });
    expect(button("Suggérer une définition").title).toBe("Suggérer une définition");
    expect(screen.queryByRole("button", { name: "Modèle" })).toBeNull();
  });
});

describe("LlmAssistButton : désactivé et en chargement", () => {
  it("désactivé : n'émet rien et porte le message d'indisponibilité en infobulle", async () => {
    const { emitted } = setup({ disabled: true, disabledHint: HINT });
    expect(button("Aide IA").disabled).toBe(true);
    expect(button("Aide IA").title).toBe(HINT);
    button("Aide IA").click(); // clic natif : fireEvent ignorerait l'attribut disabled
    expect(emitted().click).toBeUndefined();
  });

  it("actif : le message d'indisponibilité n'apparaît pas", () => {
    setup({ disabledHint: HINT });
    expect(button("Aide IA").getAttribute("title")).toBeNull();
  });

  it("en chargement : nom « Génération... », bouton et sélecteur désactivés", () => {
    setup({ loading: true });
    expect(button("Génération...").disabled).toBe(true);
    expect(button("Modèle").disabled).toBe(true);
  });

  it("en chargement compact : le nom reste le libellé", () => {
    setup({ compact: true, loading: true });
    expect(button("Aide IA").disabled).toBe(true);
  });
});

describe("LlmAssistButton : aria-describedby", () => {
  it("relie le bouton au message affiché par le parent", () => {
    const message = document.body.appendChild(document.createElement("p"));
    message.id = "hint";
    message.textContent = HINT;
    setup({ disabled: true, describedby: "hint" });
    expect(screen.getByRole("button", { name: "Aide IA", description: HINT })).toBeTruthy();
    message.remove();
  });

  it("sans describedby : pas d'attribut", async () => {
    const { rerender } = setup({ describedby: "hint" });
    await rerender({ describedby: "" });
    expect(button("Aide IA").hasAttribute("aria-describedby")).toBe(false);
  });
});