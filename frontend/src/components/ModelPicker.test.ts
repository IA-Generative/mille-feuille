import { fireEvent, render, screen } from "@testing-library/vue";
import { beforeEach, describe, expect, it, vi } from "vitest";

import { button, click } from "@/test/listEditor";
import { mockApi } from "@/test/mockApi";
import { freshImport } from "@/test/singletons";

// Module neuf à chaque test : useModels ne charge le catalogue qu'une fois par module.
let ModelPicker: typeof import("@/components/ModelPicker.vue").default;
beforeEach(async () => {
  ModelPicker = (await freshImport(() => import("@/components/ModelPicker.vue"))).default;
});

const catalogue = (...ids: string[]) => mockApi.get("/api/models", { models: ids.map((id) => ({ id })) });
const setup = (props: Record<string, unknown> = {}) => render(ModelPicker, { props: { modelValue: "", ...props } });
const options = () => screen.queryAllByRole("option").map((o) => o.textContent!.trim());
const option = (name: string) => screen.getByRole("option", { name });

async function open() {
  await click("Modèle");
}

describe("ModelPicker : liste et sélection", () => {
  it("affiche « Auto » par défaut puis les modèles chargés", async () => {
    catalogue("modele-a", "modele-b");
    setup();
    expect(button("Modèle").textContent!.trim()).toBe("Auto");
    await open();
    await vi.waitFor(() => expect(options()).toEqual(["Auto", "modele-a", "modele-b"]));
    expect(option("Auto").getAttribute("aria-selected")).toBe("true");
    expect(option("modele-a").getAttribute("aria-selected")).toBe("false");
  });

  it.each(["click", "Enter", " "])("sélectionne avec « %s » et referme", async (action) => {
    catalogue("modele-a");
    const { emitted } = setup();
    await open();
    await vi.waitFor(() => option("modele-a"));
    if (action === "click") await fireEvent.click(option("modele-a"));
    else await fireEvent.keyDown(option("modele-a"), { key: action });
    expect(emitted()["update:modelValue"]).toEqual([["modele-a"]]);
    expect(screen.queryByRole("listbox")).toBeNull();
  });

  it("choisir la valeur courante n'émet rien", async () => {
    catalogue();
    const { emitted } = setup();
    await open();
    await fireEvent.click(option("Auto"));
    expect(emitted()["update:modelValue"]).toBeUndefined();
  });

  it("une valeur absente du catalogue reste affichée", () => {
    catalogue();
    setup({ modelValue: "ancien-modele" });
    expect(button("Modèle").textContent!.trim()).toBe("ancien-modele");
  });

  it.each([
    ["liste vide", () => catalogue()],
    ["erreur de chargement (503)", () => mockApi.fail("GET", "/api/models", 503, "hub non configuré")],
  ])("%s : seul « Auto » est proposé", async (_cas, arrange) => {
    arrange();
    setup();
    await vi.waitFor(() => expect(mockApi.calls).toHaveLength(1));
    await open();
    expect(options()).toEqual(["Auto"]);
  });
});

describe("ModelPicker : accessibilité", () => {
  beforeEach(() => {
    catalogue("modele-a");
  });

  it("bouton et liste : aria-haspopup, aria-expanded, aria-controls, nom", async () => {
    setup();
    const trigger = button("Modèle");
    expect(trigger.getAttribute("aria-haspopup")).toBe("listbox");
    expect(trigger.getAttribute("aria-expanded")).toBe("false");
    await open();
    expect(trigger.getAttribute("aria-expanded")).toBe("true");
    expect(screen.getByRole("listbox", { name: "Modèle" }).id).toBe(trigger.getAttribute("aria-controls"));
    await open();
    expect(trigger.getAttribute("aria-expanded")).toBe("false");
  });

  it("les options sont atteignables au clavier", async () => {
    setup();
    await open();
    expect(screen.getAllByRole("option").every((o) => o.tabIndex === 0)).toBe(true);
  });

  it("Échap ferme la liste, rend le focus au bouton et ne remonte pas", async () => {
    const parent = vi.fn();
    setup();
    await open();
    document.body.addEventListener("keydown", parent);
    option("Auto").focus();
    await fireEvent.keyDown(option("Auto"), { key: "Escape" });
    document.body.removeEventListener("keydown", parent);
    expect(screen.queryByRole("listbox")).toBeNull();
    expect(document.activeElement).toBe(button("Modèle"));
    expect(parent).not.toHaveBeenCalled();
  });

  it("un clic à l'extérieur ferme la liste", async () => {
    setup();
    await open();
    await fireEvent.mouseDown(document.body);
    await fireEvent.click(document.body);
    expect(screen.queryByRole("listbox")).toBeNull();
  });

  it("désactivé : ne s'ouvre pas", async () => {
    setup({ disabled: true });
    await open();
    expect(screen.queryByRole("listbox")).toBeNull();
  });

  // Défaut connu : aria-label écrase le contenu du bouton, le modèle sélectionné n'est pas dans son nom.
  it.fails("le nom du bouton contient le modèle sélectionné", () => {
    setup({ modelValue: "modele-a" });
    expect(screen.getByRole("button", { name: /modele-a/ })).toBeTruthy();
  });
});