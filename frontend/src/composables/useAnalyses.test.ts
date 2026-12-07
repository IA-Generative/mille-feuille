import { describe, expect, it } from "vitest";

import { mockApi } from "@/test/mockApi";
import { freshImport } from "@/test/singletons";

// Module neuf à chaque test : `summaries`, `cache` et la pagination sont des variables de module.
const load = async () => (await freshImport(() => import("@/composables/useAnalyses"))).useAnalyses();

const DATE = "2026-01-01T00:00:00Z";
const UUID = "11111111-2222-3333-4444-555555555555";
const version = <T>(content: T) => ({ id: "v1", content, created_at: DATE });
const mapped = <T>(content: T) => ({ id: "v1", content, createdAt: DATE });

const apiStatus = { id: "s1", name: "Nouveau", color: "blue", position: 0, is_initial: true, is_final: false };
const status = { id: "s1", name: "Nouveau", color: "blue", position: 0, isInitial: true, isFinal: false };
const apiDue = { default_due_days: 30, thresholds: { far_color: "green", steps: [{ days: 5, color: "orange" }], overdue_color: "red" } };
const due = { defaultDueDays: 30, thresholds: { farColor: "green", steps: [{ days: 5, color: "orange" }], overdueColor: "red" } };
const apiZone = { example_id: "e1", page_number: 2, x0: 0, y0: 0, x1: 1, y1: 1 };
const zone = { exampleId: "e1", pageNumber: 2, x0: 0, y0: 0, x1: 1, y1: 1 };

const apiAgent = (extra: object = {}) => ({
  id: "g1", name: "Agent", prompt: "p", prompt_versions: [version("ancien")],
  tools: ["ocr"], tools_versions: [version(["ocr"])], output: true, output_versions: [version(false)],
  model: null, model_versions: [version("m")], ...extra,
});

/** Le strict minimum : tous les champs facultatifs sont absents. */
const minimal = (extra: object = {}) => ({
  id: "a1", name: "Analyse", description: "d", created_at: DATE, version: 1,
  classification: { prompt: "", prompt_versions: [], labels: [], labels_versions: [] },
  extraction: { prompt: "", prompt_versions: [], entities: [], entities_versions: [] },
  due_settings: { thresholds: { far_color: "green", steps: [], overdue_color: "red" } },
  agents: [],
  ...extra,
});

const full = minimal({
  theme_id: "t1", theme_versions: [version({ id: "t1", name: "Thème" })], created_by: "u1",
  name_versions: [version("Avant")], description_versions: [version("avant")],
  classification: {
    prompt: "pc", prompt_versions: [version("x")],
    labels: [{ id: "l1", name: "Facture", definition: "f" }],
    labels_versions: [version([{ id: "l1", name: "Facture", definition: "f" }])],
  },
  extraction: {
    prompt: "pe", prompt_versions: [version("y")],
    entities: [{ id: "n1", name: "montant", definition: "m", type: "nombre", nature: "sémantique", label_ids: ["l1"], zones: [apiZone], group: "Lignes", identifies: true, multiple: false }],
    entities_versions: [version([{ id: "n1", name: "montant", definition: "m", type: "nombre" }])],
    groups: [{ id: "gr1", name: "Lignes", instructions: "i", cardinality: "plusieurs", label_ids: ["l1"], zones: [apiZone] }],
  },
  statuses: [apiStatus], statuses_versions: [version([apiStatus])],
  custom_fields: [{ id: "c1", name: "Coût", definition: "d", type: "montant", required: true, default_value: "1", choices: ["a"], currency: "USD" }],
  custom_fields_versions: [version([{ id: "c1", name: "Coût", type: "texte", required: false }])],
  due_settings: apiDue, due_settings_versions: [version(apiDue)],
  agents: [apiAgent()],
});

describe("useAnalyses : conversion d'une analyse complète", () => {
  async function fetched() {
    mockApi.get("/api/analyses/a1", full);
    return (await load()).fetchAnalyse("a1");
  }

  it("champs généraux, thème et versions", async () => {
    expect(await fetched()).toMatchObject({
      themeId: "t1", themeVersions: [mapped({ id: "t1", name: "Thème" })], createdBy: "u1", createdAt: DATE,
      nameVersions: [mapped("Avant")], descriptionVersions: [mapped("avant")],
    });
  });

  it("classification et extraction (entités, zones, groupes)", async () => {
    const analyse = await fetched();
    expect(analyse.classification.promptVersions).toEqual([mapped("x")]);
    expect(analyse.classification.labelsVersions[0].content).toEqual([{ id: "l1", name: "Facture", definition: "f" }]);
    expect(analyse.extraction.entities[0]).toMatchObject({
      nature: "sémantique", labelIds: ["l1"], zones: [zone], groupName: "Lignes", groupId: "gr1", identifies: true, multiple: false,
    });
    expect(analyse.extraction.groups).toEqual([
      { id: "gr1", name: "Lignes", instructions: "i", cardinality: "plusieurs", labelIds: ["l1"], zones: [zone] },
    ]);
    expect(analyse.extraction.entitiesVersions[0].content[0]).toMatchObject({ nature: "entité", labelIds: [] });
  });

  it("statuts, échéance, champs personnalisés et agents", async () => {
    const analyse = await fetched();
    expect(analyse.statuses).toEqual([status]);
    expect(analyse.statusesVersions).toEqual([mapped([status])]);
    expect(analyse.dueSettings).toEqual(due);
    expect(analyse.dueSettingsVersions).toEqual([mapped(due)]);
    expect(analyse.customFields).toEqual([
      { id: "c1", name: "Coût", definition: "d", type: "montant", required: true, defaultValue: "1", choices: ["a"], currency: "USD" },
    ]);
    expect(analyse.agents[0]).toMatchObject({
      promptVersions: [mapped("ancien")], toolsVersions: [mapped(["ocr"])], outputVersions: [mapped(false)], modelVersions: [mapped("m")],
    });
  });
});

describe("useAnalyses : champs absents", () => {
  it("pose les valeurs par défaut", async () => {
    mockApi.get("/api/analyses/a1", minimal());
    const analyse = await (await load()).fetchAnalyse("a1");
    expect(analyse).toMatchObject({
      themeId: null, themeVersions: [], createdBy: null, nameVersions: [], descriptionVersions: [],
      statuses: [], statusesVersions: [], customFields: [], customFieldsVersions: [], dueSettingsVersions: [],
    });
    expect(analyse.dueSettings.defaultDueDays).toBeNull();
    expect(analyse.extraction.groups).toEqual([]);
  });

  it("entité, groupe, zone et champ personnalisé incomplets", async () => {
    mockApi.get("/api/analyses/a1", minimal({
      extraction: {
        prompt: "", prompt_versions: [], entities_versions: [],
        entities: [{ id: "n1", name: "n", definition: "d", type: "texte", group: "Absent", zones: [{ example_id: null, x0: 0, y0: 0, x1: 1, y1: 1 }] }],
        groups: [{ id: "gr1", name: "Lignes", cardinality: "unique" }],
      },
      custom_fields: [{ id: "c1", name: "Coût", type: "texte", required: false }],
    }));
    const analyse = await (await load()).fetchAnalyse("a1");
    expect(analyse.extraction.entities[0]).toMatchObject({
      nature: "entité", labelIds: [], groupId: null, identifies: false, multiple: false, zones: [{ exampleId: null, pageNumber: null }],
    });
    expect(analyse.extraction.groups[0]).toMatchObject({ instructions: "", labelIds: [], zones: [] });
    expect(analyse.customFields[0]).toMatchObject({ definition: "", defaultValue: null, choices: [], currency: "EUR" });
  });
});

describe("useAnalyses : liste et état partagé", () => {
  const summary = { id: "a1", name: "Analyse", description: "d", created_at: DATE, agent_count: 0 };
  const listReply = { items: [summary], total: 41, page: 2, page_size: 20, pages: 3 };

  it("convertit les résumés et la pagination, partagés entre les appels", async () => {
    mockApi.get("/api/analyses?page=2&page_size=20", listReply);
    const { useAnalyses } = await freshImport(() => import("@/composables/useAnalyses"));
    await useAnalyses().fetchList(2, 20);
    const other = useAnalyses();
    expect(other.list.value).toEqual([
      { id: "a1", name: "Analyse", description: "d", createdAt: DATE, agentCount: 0, themeId: null, createdBy: null, statuses: [] },
    ]);
    expect([other.total.value, other.pageCount.value, other.currentPage.value, other.pageSize.value]).toEqual([41, 3, 2, 20]);
  });

  it("repart d'un état vide", async () => {
    const { list, total, getById } = await load();
    expect(list.value).toEqual([]);
    expect(total.value).toBe(0);
    expect(getById("a1")).toBeUndefined();
  });

  it.each([
    ["t1", "theme_id=t1"],
    [null, "unthemed=true"],
  ])("fetchPage (thème %s) sans toucher à la liste partagée", async (themeId, expected) => {
    mockApi.get(/^\/api\/analyses\?/, { items: [summary], pages: 1 });
    const { fetchPage, list } = await load();
    const page = await fetchPage({ page: 1, size: 5, q: "abc", themeId });
    expect(page.items[0].agentCount).toBe(0);
    expect(mockApi.calls[0].path).toContain(`q=abc&${expected}`);
    expect(list.value).toEqual([]);
  });

  it("ne met rien en cache si le chargement échoue", async () => {
    mockApi.fail("GET", "/api/analyses/a1", 404, "Analyse introuvable");
    const { fetchAnalyse, getById } = await load();
    await expect(fetchAnalyse("a1")).rejects.toMatchObject({ status: 404 });
    expect(getById("a1")).toBeUndefined();
  });

  it("create met en cache puis recharge la page 1 ; remove et forget", async () => {
    mockApi.post("/api/analyses", minimal());
    mockApi.get("/api/analyses?page=1&page_size=20", { ...listReply, page: 1 });
    mockApi.on("DELETE", "/api/analyses/a1");
    const { create, remove, forget, getById } = await load();
    await create("Analyse", "d");
    expect(mockApi.calls[0].body).toEqual({ name: "Analyse", description: "d" });
    await remove("a1");
    expect(getById("a1")).toBeDefined(); // gardée en cache jusqu'à forget
    forget("a1");
    expect(getById("a1")).toBeUndefined();
  });

  it("addAgent complète le cache et le compteur ; une mise à jour remplace l'agent", async () => {
    mockApi.get("/api/analyses?page=1&page_size=20", { ...listReply, page: 1 });
    mockApi.get("/api/analyses/a1", minimal());
    mockApi.post("/api/analyses/a1/agents", apiAgent());
    mockApi.on("PUT", "/api/analyses/a1/agents/g1/prompt", apiAgent({ prompt: "nouveau" }));
    const { fetchList, fetchAnalyse, addAgent, updateAgentPrompt, getById, list } = await load();
    await fetchList(1, 20);
    await fetchAnalyse("a1");
    await addAgent("a1", "Agent", "p");
    expect(list.value[0].agentCount).toBe(1);
    await updateAgentPrompt("a1", "g1", "nouveau");
    expect(getById("a1").agents.map((a) => a.prompt)).toEqual(["nouveau"]);
  });
});

describe("useAnalyses : corps envoyés en snake_case", () => {
  it("entités : écarte les identifiants locaux et les zones d'exemples disparus", async () => {
    mockApi.on("PUT", "/api/analyses/a1/extraction/entities", minimal());
    const { updateExtractionEntities } = await load();
    await updateExtractionEntities(
      "a1",
      [{ id: "entity-1", name: "n", definition: "d", type: "texte", nature: "entité", labelIds: [UUID, "label-1"], zones: [zone], groupId: "group-1" }],
      [{ id: "group-1", name: " Lignes ", instructions: "", cardinality: "plusieurs", labelIds: [], zones: [] }],
    );
    const body = mockApi.calls[0].body as any;
    expect(body.entities[0]).toMatchObject({
      label_ids: [UUID], group: "Lignes", identifies: false, multiple: false,
      zones: [{ example_id: null, page_number: null }],
    });
    expect(body.entities[0].id).toBeUndefined();
    expect(body.groups[0].name).toBe("Lignes");
  });

  it("échéance, statuts et champs personnalisés", async () => {
    mockApi.on("PUT", /^\/api\/analyses\/a1\//, minimal());
    const { updateDueSettings, updateStatuses, updateCustomFields } = await load();
    await updateDueSettings("a1", due);
    await updateStatuses("a1", [{ id: null, name: "Clos", color: "green", isInitial: false, isFinal: true } as any]);
    await updateCustomFields("a1", [{ id: "new", name: "Coût", definition: "", type: "texte", required: false, defaultValue: null, choices: [], currency: "EUR" } as any], true, new Set(["new"]));
    const [dueBody, statusBody, fieldsBody] = mockApi.calls.map((c) => c.body as any);
    expect(dueBody).toEqual(apiDue);
    expect(statusBody.statuses[0]).toMatchObject({ is_initial: false, is_final: true });
    expect(fieldsBody).toMatchObject({ purge_removed: true, fields: [{ id: null, default_value: null }] });
  });
});