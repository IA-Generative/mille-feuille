import { flushPromises, mount } from "@vue/test-utils";
import { describe, expect, it, vi } from "vitest";

import ResultActions from "./ResultActions.vue";

const base = {
  resultId: "a",
  value: "800",
  type: "nombre" as const,
  state: "modèle",
  decidable: true,
  readOnly: false,
  busy: false,
  versions: null,
  startCorrection: vi.fn(async () => true),
  correct: vi.fn(async () => true),
};
const open = (props: Record<string, unknown> = {}) => mount(ResultActions, { props: { ...base, ...props } });
const button = (view: ReturnType<typeof open>, label: string) => view.findAll("button").find((b) => b.text() === label)!;

describe("actions sur un résultat", () => {
  it("corrige avec une saisie adaptée au type", async () => {
    const correct = vi.fn(async () => true);
    const view = open({ correct });
    await button(view, "Corriger").trigger("click");
    await flushPromises();
    expect(view.find("input").attributes("type")).toBe("number");
    await view.find("input").setValue("850");
    await view.find("form").trigger("submit");
    await flushPromises();
    expect(correct).toHaveBeenCalledWith("850");
    expect(view.find("form").exists()).toBe(false);
  });

  it("garde la saisie quand la correction est refusée", async () => {
    const view = open({ type: "texte", correct: vi.fn(async () => false) });
    await button(view, "Corriger").trigger("click");
    await flushPromises();
    await view.find("input").setValue("neuf cents");
    await view.find("form").trigger("submit");
    await flushPromises();
    expect(view.find("input").element.value).toBe("neuf cents");
  });

  it("garde une saisie libre pour une valeur qu'un champ spécialisé ne saurait pas lire", async () => {
    const view = open({ value: "800 euros" });
    await button(view, "Corriger").trigger("click");
    await flushPromises();
    expect([view.find("input").attributes("type"), view.find("input").element.value]).toEqual(["text", "800 euros"]);
  });

  it("propose les labels de l'analyse pour un classement", async () => {
    const view = open({ type: "label", value: "Bail", options: ["Bail", "Avenant"] });
    await button(view, "Corriger").trigger("click");
    await flushPromises();
    expect(view.findAll("option").map((o) => o.text())).toEqual(["Bail", "Avenant"]);
  });

  it("ne propose aucune décision sans le droit, seulement l'historique", () => {
    const view = open({ readOnly: true });
    expect(view.findAll("button").map((b) => b.text())).toEqual(["Historique"]);
  });
});
