import { flushPromises, mount } from "@vue/test-utils";
import { describe, expect, it, vi } from "vitest";

import AnalyseReferenceTab from "@/pages/analyse/AnalyseReferenceTab.vue";

import { usePageSize } from "@/composables/usePageSize";
import type { DefinitionScore } from "@/types/referenceSet";

import { commonTotals, compareRows } from "./compare";
import { scores, total } from "./scores";

const version = (number: number) => ({
  number,
  created_at: "2026-11-28T09:30:00Z",
  created_by: "u",
  created_by_name: "Personne Exemple",
  pages: 3,
  dossiers: 1,
});
const server = vi.hoisted(() => ({ numbers: [1] }));
vi.mock("vue-router", () => ({ useRoute: () => ({ params: { id: "a1" } }) }));
vi.mock("@/utils/api", () => ({
  userMessage: (_: unknown, message: string) => message,
  apiFetch: vi.fn(async (url: string, options?: { method?: string }) => {
    if (url.endsWith("/preview"))
      return { pages: 4, dossiers: 2, set_aside: { pending: 3, unfinished: 0, outdated: 1 } };
    if (options?.method === "POST") server.numbers.unshift(server.numbers[0] + 1);
    return options?.method === "POST" ? version(server.numbers[0]) : server.numbers.map(version);
  }),
}));

const open = () => mount(AnalyseReferenceTab);

describe("jeu de référence", () => {
  it("calcule précision, rappel et F1, sans confondre « aucun cas » et zéro", () => {
    expect(scores({ right: 6, extra: 2, missed: 4 })).toEqual({ precision: 0.75, recall: 0.6, f1: 2 / 3 });
    expect(scores({ right: 0, extra: 0, missed: 3 })).toEqual({ precision: null, recall: 0, f1: 0 });
    expect(total([{ right: 1, extra: 2, missed: 3 }, { right: 4, extra: 5, missed: 6 }])).toEqual({ right: 5, extra: 7, missed: 9 });
  });

  it("fige une nouvelle version et dit que les mesures restent un aperçu", async () => {
    const view = open();
    await flushPromises();
    expect(view.text()).toContain("les chiffres ci-dessous sont inventés");
    expect(view.text()).toContain("Écartées : 3 où des résultats attendent une décision, 1 à revérifier.");
    await view.findAll("button").find((b) => b.text() === "Figer une nouvelle version")!.trigger("click");
    await flushPromises();
    expect(view.find("#reference-version").findAll("option")).toHaveLength(2);
    expect(view.text()).toContain("Version 2 figée.");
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
    await view.find('input[name="reference-compare"][value="v3"]').setValue();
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

  it("explique en phrases une version seule, puis la comparaison", async () => {
    const view = open();
    expect(view.find(".rx").text()).toContain("Sur 73 résultats attendus, la version v4 en trouve 61 et en manque 12.");
    expect(view.find(".rx").text()).toContain("type de bail : aucune page relue depuis son ajout.");
    await view.find('input[name="reference-compare"][value="v3"]').setValue();
    const text = view.find(".rx").text();
    expect(text).toContain("v4 fait mieux que v3 dans l'ensemble, mais pas partout");
    expect(text).toContain("date de prise d'effet : 81 % → 77 % (1 manqué de plus).");
    expect(text).toContain("loyer mensuel : 71 % → 86 % (3 manqués de moins, 2 en trop de moins). Sa définition a aussi changé.");
    expect(text).toContain("1 résolue, 1 nouvelle");
    expect(text).toContain("ancienne référence : retirée dans v4.");
  });

  it("pagine les tableaux et revient à la première page quand on filtre", async () => {
    const size = usePageSize();
    const before = size.value;
    size.value = 5;
    try {
      const view = mount(AnalyseReferenceTab, { global: { stubs: { DsfrPagination: true } } });
      expect(view.findAll("tbody tr")).toHaveLength(5);
      expect(view.text()).toContain("1–5 sur 6");
      await view.find('input[name="reference-compare"][value="v3"]').setValue();
      expect(view.text()).toContain("1–5 sur 7");
      view.findAllComponents({ name: "DsfrPagination" })[0].vm.$emit("update:currentPage", 1);
      await view.vm.$nextTick();
      expect(view.findAll("tbody tr")).toHaveLength(2);
      await view.find(".rc__only input").setValue(true);
      expect(view.text()).toContain("1–5 sur 6");
    } finally {
      size.value = before;
    }
  });
});

