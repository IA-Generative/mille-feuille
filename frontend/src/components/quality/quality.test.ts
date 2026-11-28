import { fireEvent, render, screen } from "@testing-library/vue";
import VueDsfr from "@gouvminint/vue-dsfr";
import { describe, expect, it } from "vitest";

import AdminChatQualityTab from "@/components/admin/AdminChatQualityTab.vue";
import ChatReviewCard from "@/components/quality/ChatReviewCard.vue";
import ElementVerdictBar from "@/components/quality/ElementVerdictBar.vue";
import { seedColleagueVerdict } from "@/composables/useElementVerdicts";
import { useReviewCards } from "@/composables/useReviewCards";
import AnalyseQualityTab from "@/pages/analyse/AnalyseQualityTab.vue";
import { guideSteps } from "@/pages/analyse/analyseGroups";

const global = { plugins: [VueDsfr], stubs: { VIcon: true } };

describe("ElementVerdictBar", () => {
  it("ajoute chaque avis sans effacer les précédents", async () => {
    render(ElementVerdictBar, { props: { elementId: "e1", versionId: "v1", label: "Adresse" }, global });

    await fireEvent.click(screen.getByRole("button", { name: "Juste : Adresse" }));
    expect(screen.getByRole("status").textContent).toBe("Adresse : jugé juste.");

    await fireEvent.click(screen.getByRole("button", { name: "Faux : Adresse" }));
    await fireEvent.click(screen.getByLabelText("Mauvaise page ou source"));
    await fireEvent.click(screen.getByRole("button", { name: "Enregistrer" }));

    expect(screen.getByText(/Votre avis : Faux · Mauvaise page ou source/)).toBeTruthy();
    await fireEvent.click(screen.getByRole("button", { name: "Avis (2)" }));
    expect(screen.getAllByRole("listitem")).toHaveLength(2);
  });

  it("montre l'avis des autres à côté du sien", () => {
    seedColleagueVerdict("e3", "incorrect", "wrong_class");
    render(ElementVerdictBar, { props: { elementId: "e3", versionId: "v1", label: "Classe" }, global });

    expect(screen.getByText(/autres avis : 1 faux/)).toBeTruthy();
  });
});

describe("ChatReviewCard", () => {
  it("montre d'abord les résultats les moins sûrs, puis les autres à la demande", async () => {
    const { cards } = useReviewCards();
    render(ChatReviewCard, { props: { card: cards[1]!, dossierId: "d1" }, global: { ...global, stubs: { ...global.stubs, RouterLink: true } } });

    const lines = screen.getAllByText(/confiance/).map((node) => node.textContent);
    expect(lines[0]).toMatch(/52 %/);
    expect(lines).toHaveLength(5);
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
