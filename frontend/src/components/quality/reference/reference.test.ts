import { mount } from "@vue/test-utils";
import { describe, expect, it } from "vitest";

import AnalyseReferenceTab from "@/pages/analyse/AnalyseReferenceTab.vue";

import { scores, total } from "./scores";

const open = () =>
  mount(AnalyseReferenceTab, {
    global: {
      stubs: {
        DsfrButton: { props: ["label", "disabled"], template: '<button :disabled="disabled">{{ label }}</button>' },
      },
    },
  });

describe("jeu de référence", () => {
  it("calcule précision, rappel et F1, sans confondre « aucun cas » et zéro", () => {
    expect(scores({ right: 6, extra: 2, missed: 4 })).toEqual({ precision: 0.75, recall: 0.6, f1: 2 / 3 });
    expect(scores({ right: 0, extra: 0, missed: 3 })).toEqual({ precision: null, recall: 0, f1: 0 });
    expect(total([{ right: 1, extra: 2, missed: 3 }, { right: 4, extra: 5, missed: 6 }])).toEqual({ right: 5, extra: 7, missed: 9 });
  });

  it("dit que c'est un aperçu et fige une nouvelle version", async () => {
    const view = open();
    expect(view.text()).toContain("ces chiffres sont inventés");
    await view.findAll("button").find((b) => b.text() === "Figer une nouvelle version")!.trigger("click");
    expect(view.find("#reference-version").findAll("option")).toHaveLength(3);
    expect(view.text()).toContain("Version 3 figée");
  });

  it("montre l'écart quand on compare, et filtre les erreurs", async () => {
    const view = open();
    expect(view.text()).not.toContain("Écart de F1");
    await view.find("#reference-compare").setValue("previous");
    expect(view.text()).toContain("Écart de F1");
    await view.find("#reference-error-type").setValue("missed");
    expect(view.findAll(".re__item")).toHaveLength(1);
  });
});
