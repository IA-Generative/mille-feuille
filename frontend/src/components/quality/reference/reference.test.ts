import { flushPromises, mount, RouterLinkStub } from "@vue/test-utils";
import { describe, expect, it, vi } from "vitest";

import AnalyseReferenceTab from "@/pages/analyse/AnalyseReferenceTab.vue";

import { usePageSize } from "@/composables/usePageSize";
import type { DefinitionScore } from "@/types/referenceSet";

import { commonTotals, compareRows } from "./compare";
import { scores, total } from "./scores";

const server = vi.hoisted(() => {
  const score = (id: string, name: string, [right, extra, missed]: number[], revision = "a", covered = true) => ({
    id,
    kind: id.startsWith("l") ? "classification" : "entity",
    name,
    revision,
    covered,
    right,
    extra,
    missed,
  });
  const measure = (id: string, analyse_version: string, scores: unknown[], status = "terminée") => ({
    id,
    analyse_version,
    status,
    models: ["modele-exemple"],
    created_at: "2026-11-29T09:30:00Z",
    created_by_name: "Personne Exemple",
    total: 6,
    done: 6,
    failed_pages: 0,
    input_tokens: 1200,
    output_tokens: 300,
    scores,
  });
  const measures = [
    measure("m4", "v4", [
      score("l1", "Contrat de location", [18, 1, 0]),
      score("l2", "Pièce d'identité", [11, 0, 1]),
      score("e1", "loyer mensuel", [15, 2, 3], "b"),
      score("e2", "date de prise d'effet", [12, 1, 6]),
      score("e4", "dépôt de garantie", [5, 1, 2]),
      score("e5", "type de bail", [0, 0, 0], "a", false),
    ]),
    measure("m3", "v3", [
      score("l1", "Contrat de location", [16, 3, 2]),
      score("l2", "Pièce d'identité", [11, 0, 1]),
      score("e1", "loyer", [12, 4, 6]),
      score("e2", "date de prise d'effet", [13, 1, 5]),
      score("e3", "ancienne référence", [2, 0, 2]),
    ]),
  ];
  return { numbers: [1], measures, calls: [] as string[] };
});
const version = (number: number) => ({
  number,
  created_at: "2026-11-28T09:30:00Z",
  created_by: "u",
  created_by_name: "Personne Exemple",
  pages: 3,
  dossiers: 1,
});
vi.mock("vue-router", async () => ({
  RouterLink: (await import("@vue/test-utils")).RouterLinkStub,
  useRoute: () => ({ params: { id: "a1" } }),
}));
vi.mock("@/utils/api", () => ({
  userMessage: (_: unknown, message: string) => message,
  apiFetch: vi.fn(async (url: string, options?: { method?: string }) => {
    server.calls.push(`${options?.method ?? "GET"} ${url}`);
    if (url.endsWith("/preview"))
      return { pages: 4, dossiers: 2, set_aside: { pending: 3, unfinished: 0, outdated: 1 } };
    if (url.includes("/errors?")) {
      const against = url.includes("against=");
      return {
        items: [
          {
            id: "e1",
            type: "missed",
            name: "date de prise d'effet",
            expected: "3 mai 2026",
            found: null,
            dossier_id: "d9",
            document_id: "doc9",
            document_name: "bail-exemple.pdf",
            page: 1,
            status: against ? "new" : null,
          },
        ],
        total: 12,
        hidden: 2,
        counts: against ? { new: 1, solved: 1, still: 2 } : null,
      };
    }
    if (url.endsWith("/measures")) return options?.method === "POST" ? server.measures[0] : server.measures;
    if (options?.method === "POST") server.numbers.unshift(server.numbers[0] + 1);
    return options?.method === "POST" ? version(server.numbers[0]) : server.numbers.map(version);
  }),
}));

async function open(options = {}) {
  const view = mount(AnalyseReferenceTab, options);
  await flushPromises();
  return view;
}
async function compareWith(view: Awaited<ReturnType<typeof open>>, analyseVersion: string) {
  await view.find(`input[name="reference-compare"][value="${analyseVersion}"]`).setValue();
  await flushPromises();
}

describe("jeu de référence", () => {
  it("calcule précision, rappel et F1, sans confondre « aucun cas » et zéro", () => {
    expect(scores({ right: 6, extra: 2, missed: 4 })).toEqual({ precision: 0.75, recall: 0.6, f1: 2 / 3 });
    expect(scores({ right: 0, extra: 0, missed: 3 })).toEqual({ precision: null, recall: 0, f1: 0 });
    expect(total([{ right: 1, extra: 2, missed: 3 }, { right: 4, extra: 5, missed: 6 }])).toEqual({ right: 5, extra: 7, missed: 9 });
  });

  it("fige une nouvelle version et mesure à la demande", async () => {
    const view = await open();
    expect(view.text()).toContain("Écartées : 3 où des résultats attendent une décision, 1 à revérifier.");
    expect(view.text()).toContain(`${(1200).toLocaleString("fr-FR")} jetons en entrée`);
    const click = async (label: string) => {
      await view.findAll("button").find((b) => b.text() === label)!.trigger("click");
      await flushPromises();
    };
    await click("Mesurer la version en cours");
    expect(server.calls).toContain("POST /api/analyses/a1/reference-set/versions/1/measures");
    await click("Figer une nouvelle version");
    expect(view.find("#reference-version").findAll("option")).toHaveLength(2);
    expect(view.text()).toContain("Version 2 figée.");
  });

  it("rapproche par identifiant et ne totalise que ce qui est mesuré des deux côtés", () => {
    const row = (id: string, name: string, right: number, extra: Partial<DefinitionScore> = {}): DefinitionScore => ({
      id, name, right, extra: 0, missed: 10 - right, kind: "entity", revision: "a", covered: true, ...extra,
    });
    const rows = compareRows(
      [row("a", "loyer", 5), row("b", "ancienne", 10), row("c", "date", 5)],
      [row("a", "loyer mensuel", 10, { revision: "b" }), row("c", "date", 5), row("d", "dépôt", 1)],
    );
    const byId = Object.fromEntries(rows.map((r) => [r.id, r]));
    expect([byId.a.change, byId.a.formerName, byId.b.change, byId.c.change, byId.d.change]).toEqual(["modified", "loyer", "removed", "same", "added"]);
    expect([byId.a.delta, byId.b.delta, byId.c.delta]).toEqual([33, null, 0]);
    expect(commonTotals(rows)).toMatchObject({ count: 2, before: { right: 10, missed: 10 }, after: { right: 15, missed: 5 } });
    expect(rows[0].id).toBe("a");
  });

  it("met les différences en évidence quand on compare", async () => {
    const view = await open();
    expect(view.text()).not.toContain("Seulement les différences");
    await compareWith(view, "v3");
    const text = view.text();
    expect(text).toContain("Retirée : ancienne référence");
    expect(text).toContain("Ajoutée : dépôt de garantie");
    expect(text).toContain("Renommée : loyer → loyer mensuel");
    expect(text).toContain("sur les 4 classes et entités");
    expect(text).toContain("1 nouvelle(s), 1 résolue(s), 2 toujours là");
    expect(server.calls.at(-1)).toContain("/measures/m4/errors?page=1&page_size=10&against=m3");
    const before = view.findAll("tbody tr").length;
    await view.find(".rc__only input").setValue(true);
    expect(view.findAll("tbody tr").length).toBeLessThan(before);
  });

  it("demande les erreurs filtrées au serveur et dit celles qu'il cache", async () => {
    const view = await open();
    expect(view.text()).toContain("2 erreur(s) dans des dossiers auxquels vous n'avez pas accès.");
    await view.find("#reference-error-type").setValue("missed");
    await flushPromises();
    expect(server.calls.at(-1)).toContain("type=missed");
    expect(view.findAll(".re__item")).toHaveLength(1);
    expect(view.findComponent(RouterLinkStub).props("to")).toEqual({
      name: "dossier-detail",
      params: { id: "d9" },
      query: { document: "doc9", page: "1" },
    });
  });

  it("explique en phrases une version seule, puis la comparaison", async () => {
    const view = await open();
    expect(view.find(".rx").text()).toContain("Sur 73 résultats attendus, la version v4 en trouve 61 et en manque 12.");
    expect(view.find(".rx").text()).toContain("type de bail : aucune page relue depuis son ajout.");
    await compareWith(view, "v3");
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
      const view = await open({ global: { stubs: { DsfrPagination: true } } });
      expect(view.findAll("tbody tr")).toHaveLength(5);
      expect(view.text()).toContain("1–5 sur 6");
      await compareWith(view, "v3");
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
