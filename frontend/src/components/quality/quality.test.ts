import { fireEvent, render, screen } from "@testing-library/vue";
import VueDsfr from "@gouvminint/vue-dsfr";
import { describe, expect, it } from "vitest";
import { createMemoryHistory, createRouter } from "vue-router";
import { mount } from "@vue/test-utils";

import AdminChatQualityTab from "@/components/admin/AdminChatQualityTab.vue";
import ChatReviewCard from "@/components/quality/ChatReviewCard.vue";
import ElementVerdictBar from "@/components/quality/ElementVerdictBar.vue";
import { loadVerdicts } from "@/composables/useElementVerdicts";
import { mockApi } from "@/test/mockApi";
import AnalyseQualityTab from "@/pages/analyse/AnalyseQualityTab.vue";
import { guideSteps } from "@/pages/analyse/analyseGroups";

const global = { plugins: [VueDsfr], stubs: { VIcon: true } };

const BASE = "/api/dossiers/d1/analyses-dossier/a1";
const verdict = (id: string, value: string, mine: boolean, extra: Record<string, unknown> = {}) => ({
  id,
  element_id: "e1",
  version_id: "v1",
  verdict: value,
  reason: value === "incorrect" ? "wrong_class" : null,
  comment: "",
  author_id: mine ? "moi" : "autre",
  author_name: mine ? "Moi" : "Instructeur B",
  mine,
  created_at: `2026-11-28T10:0${id.length}:00Z`,
  ...extra,
});
const bar = (props: Record<string, unknown> = {}) =>
  render(ElementVerdictBar, {
    props: { dossierId: "d1", analysisId: "a1", elementId: "e1", versionId: "v1", label: "Adresse", ...props },
    global,
  });

describe("ElementVerdictBar", () => {
  it("ajoute un avis par l'API, sans effacer celui d'un collègue", async () => {
    mockApi.get(`${BASE}/verdicts`, [verdict("x", "incorrect", false)]);
    mockApi.post(`${BASE}/elements/e1/verdicts`, verdict("xx", "correct", true));
    await loadVerdicts("d1", "a1", true);
    bar();
    expect(screen.getByText(/autres avis : 1 faux/)).toBeTruthy();

    await fireEvent.click(screen.getByRole("button", { name: "Juste : Adresse" }));

    expect(await screen.findByText(/Votre avis : Juste/)).toBeTruthy();
    expect(screen.getByText(/autres avis : 1 faux/)).toBeTruthy();
    expect(mockApi.calls.at(-1)!.body).toEqual({ verdict: "correct", reason: null, comment: "" });
  });

  it("envoie la raison d'un « faux »", async () => {
    mockApi.get(`${BASE}/verdicts`, []);
    mockApi.post(`${BASE}/elements/e1/verdicts`, verdict("xx", "incorrect", true, { reason: "wrong_source" }));
    await loadVerdicts("d1", "a1", true);
    bar();

    await fireEvent.click(screen.getByRole("button", { name: "Faux : Adresse" }));
    await fireEvent.click(screen.getByLabelText("Mauvaise page ou source"));
    await fireEvent.click(screen.getByRole("button", { name: "Enregistrer" }));

    expect(await screen.findByText(/Votre avis : Faux · Mauvaise page ou source/)).toBeTruthy();
    expect(mockApi.calls.at(-1)!.body).toMatchObject({ verdict: "incorrect", reason: "wrong_source" });
  });

  it("dit quand l'avis n'a pas pu être enregistré", async () => {
    mockApi.get(`${BASE}/verdicts`, []);
    mockApi.fail("POST", `${BASE}/elements/e1/verdicts`, 409, "Seule l'analyse la plus récente se juge");
    await loadVerdicts("d1", "a1", true);
    bar();

    await fireEvent.click(screen.getByRole("button", { name: "Juste : Adresse" }));

    expect(await screen.findByText("Seule l'analyse la plus récente se juge")).toBeTruthy();
  });
});

describe("ChatReviewCard", () => {
  it("montre 5 résultats, les autres à la demande", async () => {
    const items = Array.from({ length: 6 }, (_, i) => ({
      elementId: `e${i}`,
      versionId: `v${i}`,
      name: `Entité ${i}`,
      value: "x",
      documentName: "doc.pdf",
      page: 1,
      confidence: 0.4 + i / 10,
    }));
    const card = { id: "c", step: "entity" as const, analysisId: "a1", finishedAt: null, items };
    render(ChatReviewCard, { props: { card, dossierId: "d1" }, global: { ...global, stubs: { ...global.stubs, RouterLink: true } } });

    expect(screen.getAllByText(/confiance/)).toHaveLength(5);
    await fireEvent.click(screen.getByRole("button", { name: "Voir les 1 autres" }));
    expect(screen.getAllByText(/confiance/)).toHaveLength(6);
  });
});

const quality = (version: string, correct: number) => ({
  version,
  model: null,
  versions: ["v4", "v3"],
  models: ["m1"],
  definitions: [{ kind: "entity", name: "Adresse", results: 10, judged: 4, correct, corrected: 2, rejected: 0, added: 1 }],
  examples: [{ name: "Adresse", model_value: "12 rue", retained_value: "12 rue des Lilas", document_name: "a.pdf", page: 1, dossier_id: "d1" }],
  technical: { dossiers: 3, failed_steps: 0, documents_without_text: 1, median_seconds: 42, tokens_per_dossier: 1200 },
  computed_at: "2026-11-28T10:00:00Z",
});

describe("AnalyseQualityTab", () => {
  const renderTab = async () => {
    const router = createRouter({
      history: createMemoryHistory(),
      routes: [{ path: "/analyses/:id/qualite", component: AnalyseQualityTab }, { path: "/:p(.*)*", component: { template: "<div />" } }],
    });
    await router.push("/analyses/an1/qualite");
    render(AnalyseQualityTab, { global: { ...global, plugins: [VueDsfr, router] } });
  };

  it("ne compte juste que ce qui est jugé, et compare deux versions", async () => {
    mockApi.get("/api/analyses/an1/quality", quality("v4", 3));
    mockApi.get("/api/analyses/an1/quality?version=v3", quality("v3", 1));
    await renderTab();

    expect(await screen.findByText("Un résultat non jugé n'est pas compté juste")).toBeTruthy();
    expect(screen.getAllByText("75 %").length).toBeGreaterThan(0);
    await fireEvent.update(screen.getByLabelText("Comparer avec"), "v3");
    expect(await screen.findByText("+50 pts")).toBeTruthy();
  });

  it("dit quand le rôle ne permet pas de voir les métriques", async () => {
    mockApi.fail("GET", "/api/analyses/an1/quality", 403, "Votre rôle ne permet pas cette action.");
    await renderTab();

    expect(await screen.findByText("Votre rôle ne permet pas cette action.")).toBeTruthy();
  });

  it("reste hors de l'assistant pas à pas", () => {
    expect(guideSteps(true).some((step) => step.routeName === "analyse-quality")).toBe(false);
  });
});

describe("AdminChatQualityTab", () => {
  it("montre les chiffres et ouvre une réponse à auditer", async () => {
    mockApi.get("/api/admin/chat-quality?days=30", {
      days: 30, answers: 10, up: 3, down: 1, reasons: { incorrect_answer: 1, not_useful: 0, questionable_sources: 0, inappropriate_tone: 0, other: 0 },
      median_seconds: 6.2, slow_seconds: 20, error_rate: 0, tool_calls_per_answer: 1.5, tokens_by_model: [],
    });
    const entry = { message_id: "m1", dossier_id: "d1", dossier_name: "D", analyse_name: "Titre de séjour", rated_at: "2026-11-28T10:00:00Z", reasons: ["incorrect_answer"], comment: "" };
    mockApi.get("/api/admin/chat-quality/audit?page_size=20", { items: [entry], total: 1, page: 1, page_size: 20 });
    mockApi.get("/api/admin/chat-quality/audit/m1", { ...entry, question: "Quand ?", answer: "Le 3 mars.", sources: [], steps: [], model: "m" });
    // L'onglet est chargé par la page d'administration quand on l'ouvre : on l'appelle ici comme elle.
    const wrapper = mount(AdminChatQualityTab, { global, attachTo: document.body });
    await (wrapper.vm as unknown as { reload: () => Promise<void> }).reload();
    await fireEvent.click(await screen.findByRole("button", { name: /Titre de séjour · Réponse incorrecte/ }));

    expect(await screen.findByText("Le 3 mars.")).toBeTruthy();
    expect(screen.getByText("6,2 s")).toBeTruthy();
    wrapper.unmount();
  });
});
