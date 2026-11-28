import { fireEvent, render, screen } from "@testing-library/vue";
import VueDsfr from "@gouvminint/vue-dsfr";
import { describe, expect, it } from "vitest";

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

describe("AnalyseQualityTab", () => {
  it("ne compte juste que ce qui est jugé, et compare deux versions", async () => {
    render(AnalyseQualityTab, { global });

    expect(screen.getByText("Un résultat non jugé n'est pas compté juste")).toBeTruthy();
    await fireEvent.update(screen.getByLabelText("Comparer avec"), "v3");
    expect(screen.getByRole("columnheader", { name: "Écart" })).toBeTruthy();
  });

  it("reste hors de l'assistant pas à pas", () => {
    expect(guideSteps(true).some((step) => step.routeName === "analyse-quality")).toBe(false);
  });
});

describe("AdminChatQualityTab", () => {
  it("montre les chiffres et ouvre une réponse à auditer", async () => {
    render(AdminChatQualityTab, { global });

    await fireEvent.click(screen.getByRole("button", { name: /Titre de séjour · Réponse incorrecte/ }));
    expect(screen.getByText(/Cette lecture est enregistrée/)).toBeTruthy();
  });
});
