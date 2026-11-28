import { fireEvent, render, screen } from "@testing-library/vue";
import VueDsfr from "@gouvminint/vue-dsfr";
import { describe, expect, it } from "vitest";

import AdminChatQualityTab from "@/components/admin/AdminChatQualityTab.vue";
import ElementVerdictBar from "@/components/quality/ElementVerdictBar.vue";
import AnalyseQualityTab from "@/pages/analyse/AnalyseQualityTab.vue";
import { guideSteps } from "@/pages/analyse/analyseGroups";

const global = { plugins: [VueDsfr], stubs: { VIcon: true } };

describe("ElementVerdictBar", () => {
  it("juge juste, puis faux avec une raison, et garde l'historique", async () => {
    render(ElementVerdictBar, { props: { elementId: "e1", versionId: "v1", label: "Adresse" }, global });

    await fireEvent.click(screen.getByRole("button", { name: "Juste : Adresse" }));
    expect(screen.getByRole("status").textContent).toBe("Adresse : jugé juste.");

    await fireEvent.click(screen.getByRole("button", { name: "Faux : Adresse" }));
    await fireEvent.click(screen.getByLabelText("Mauvaise page ou source"));
    await fireEvent.update(screen.getByLabelText("Commentaire (facultatif)"), "page 2");
    await fireEvent.click(screen.getByRole("button", { name: "Enregistrer" }));

    expect(screen.getByText(/Faux · Mauvaise page ou source/)).toBeTruthy();
    expect(screen.getByRole("button", { name: "Historique (1)" })).toBeTruthy();
  });

  it("ne permet rien sans le droit de valider", () => {
    render(ElementVerdictBar, { props: { elementId: "e2", versionId: "v1", label: "Nom", disabled: true }, global });

    expect((screen.getByRole("button", { name: "Juste : Nom" }) as HTMLButtonElement).disabled).toBe(true);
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
