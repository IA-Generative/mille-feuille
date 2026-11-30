import { mount } from "@vue/test-utils";
import { describe, expect, it } from "vitest";

import AnalyseReferenceTab from "@/pages/analyse/AnalyseReferenceTab.vue";

import type { DefinitionScore } from "@/types/referenceSet";

import { commonTotals, compareRows } from "./compare";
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

  it("rapproche par identifiant et ne totalise que ce qui est mesuré des deux côtés", () => {
    const row = (id: string, name: string, right: number, extra: Partial<DefinitionScore> = {}): DefinitionScore => ({
      id, name, right, extra: 0, missed: 10 - right, kind: "entity", revision: 1, covered: true, ...extra,
    });
    const rows = compareRows(
      [row("a", "loyer", 5), row("b", "ancienne", 10), row("c", "date", 5)],
      [row("a", "loyer mensuel", 10, { revision: 2 }), row("c", "date", 5), row("d", "dépôt", 1)],
    );
    const byId = Object.fromEntries(rows.map((r) => [r.id, r]));
    expect([byId.a.change, byId.a.formerName, byId.b.change, byId.c.change, byId.d.change]).toEqual(["modified", "loyer", "removed", "same", "added"]);
    expect([byId.a.delta, byId.b.delta, byId.c.delta]).toEqual([33, null, 0]);
    expect(commonTotals(rows)).toMatchObject({ count: 2, before: { right: 10, missed: 10 }, after: { right: 15, missed: 5 } });
    expect(rows[0].id).toBe("a");
  });

  it("met les différences en évidence quand on compare", async () => {
    const view = open();
    expect(view.text()).not.toContain("Seulement les différences");
    await view.find("#reference-compare").setValue("v3");
    const text = view.text();
    expect(text).toContain("Retirée : ancienne référence");
    expect(text).toContain("Ajoutée : dépôt de garantie");
    expect(text).toContain("Renommée : loyer → loyer mensuel");
    expect(text).toContain("sur les 4 classes et entités");
    expect(text).toContain("1 nouvelle(s), 1 résolue(s), 2 toujours là");
    const before = view.findAll("tbody tr").length;
    await view.find(".rc__only input").setValue(true);
    expect(view.findAll("tbody tr").length).toBeLessThan(before);
  });

  it("filtre les erreurs par type", async () => {
    const view = open();
    await view.find("#reference-error-type").setValue("missed");
    expect(view.findAll(".re__item")).toHaveLength(2);
  });
});
