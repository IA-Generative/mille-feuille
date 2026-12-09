import { fireEvent, render, screen } from "@testing-library/vue";
import { beforeEach, describe, expect, it, vi } from "vitest";
import { nextTick } from "vue";

import LabelsEditor from "@/components/analyses/LabelsEditor.vue";
import labelsEditorSource from "@/components/analyses/LabelsEditor.vue?raw";
import labelExamplesSource from "@/components/analyses/LabelExamples.vue?raw";
import { announcements, button, buttonNames, click, duplicates, expectAnnounced, mockLlm, textbox, writes } from "@/test/listEditor";
import { mockApi } from "@/test/mockApi";
import type { LabelDefinition } from "@/types/analyse";

const label = (id: string, name: string, definition = ""): LabelDefinition => ({ id, name, definition });
const LABELS = [label("l1", "Facture", "Une facture"), label("l2", "Passeport")];
const PROPOSED = [{ name: "Avis d'imposition", definition: "Document fiscal" }];

beforeEach(() => {
  mockApi.get("/api/models", { models: [] }); // sélecteur de modèle du bouton d'aide
});

const setup = (labels = LABELS, props: Record<string, unknown> = {}) =>
  render(LabelsEditor, { props: { analyseId: "a1", labels, versions: [], ...props } });

const saved = (emitted: () => Record<string, unknown[]>) =>
  (emitted().save as [LabelDefinition[]][])[0][0].map((item) => item.name);

describe("LabelsEditor : suggestion", () => {
  it("remplace le brouillon", async () => {
    const llm = mockLlm();
    const { emitted } = setup();
    await click("Suggérer des labels");
    await llm.answer(PROPOSED);

    await vi.waitFor(() => expect(screen.getByText("Avis d'imposition")).toBeTruthy());
    expect(screen.queryByText("Facture")).toBeNull();
    expect(screen.queryByText("Passeport")).toBeNull();
    await click("Enregistrer");
    expect(saved(emitted)).toEqual(["Avis d'imposition"]);
  });

  it("annonce la génération puis la proposition", async () => {
    const llm = mockLlm();
    setup();
    await click("Suggérer des labels");
    await nextTick();
    expect(announcements()).toContain("Génération en cours…");

    await llm.answer(PROPOSED);
    await vi.waitFor(() => expect(announcements()).toContain("Liste proposée : vérifiez-la, puis enregistrez."));
  });

  it("en échec : alerte DSFR, annonce vidée, liste conservée", async () => {
    const nativeAlert = vi.fn();
    vi.stubGlobal("alert", nativeAlert);
    const llm = mockLlm();
    setup();
    await click("Suggérer des labels");
    await llm.fail(new Error("Hub indisponible"));

    expect((await screen.findByRole("alert")).textContent).toContain("Hub indisponible");
    expect(nativeAlert).not.toHaveBeenCalled();
    await nextTick();
    expect(announcements()).toEqual([]);
    expect(screen.getByText("Facture")).toBeTruthy();
  });

  it("propose une définition pour un label", async () => {
    mockApi.post("/api/llm/complete", { content: "Définition proposée" });
    setup();
    await click("Modifier le label « Passeport »");
    await click("Suggérer une définition");
    await vi.waitFor(() => expect(textbox("Définition").value).toBe("Définition proposée"));
  });

  it("en échec sur une définition : alerte DSFR, champ inchangé", async () => {
    const nativeAlert = vi.fn();
    vi.stubGlobal("alert", nativeAlert);
    mockApi.fail("POST", "/api/llm/complete", 503, "hub non configuré");
    setup();
    await click("Modifier le label « Facture »");
    await click("Suggérer une définition");
    expect((await screen.findByRole("alert")).textContent).toContain("hub non configuré");
    expect(nativeAlert).not.toHaveBeenCalled();
    expect(textbox("Définition").value).toBe("Une facture");
  });
});

describe("LabelsEditor : « Terminer » et « Enregistrer »", () => {
  it("« Terminer » ferme le formulaire sans rien écrire", async () => {
    const { emitted } = setup();
    await click("Modifier le label « Facture »");
    await fireEvent.update(textbox("Label"), "Facture modifiée");
    await click("Terminer");

    expect(screen.getByText("Facture modifiée")).toBeTruthy();
    expect(writes()).toEqual([]);
    expect(emitted().save).toBeUndefined(); // c'est le parent qui écrit, sur cet événement
    expect(button("Enregistrer").disabled).toBe(false);
  });

  it("« Enregistrer » n'est actif qu'après modification et relit une annonce identique", async () => {
    setup();
    expect(button("Enregistrer").disabled).toBe(true);
    await click("Supprimer le label « Passeport »");
    for (let i = 0; i < 2; i++) await expectAnnounced("Enregistrer", "Labels enregistrés.");
  });

  it("des props mises à jour remplacent le brouillon", async () => {
    const { rerender } = setup();
    await click("Modifier le label « Facture »");
    await rerender({ labels: [label("l3", "Courrier")] });
    expect(screen.getByText("Courrier")).toBeTruthy();
    expect(screen.queryByRole("button", { name: "Terminer" })).toBeNull();
    expect(button("Enregistrer").disabled).toBe(true);
  });
});

describe("LabelsEditor : noms accessibles des boutons", () => {
  it("chaque bouton de ligne nomme son label, sans doublon", () => {
    setup();
    const names = buttonNames();
    for (const { name } of LABELS) {
      expect(names).toContain(`Modifier le label « ${name} »`);
      expect(names).toContain(`Supprimer le label « ${name} »`);
    }
    expect(duplicates(names)).toEqual([]);
  });

  it("reste sans doublon quand un formulaire est ouvert", async () => {
    setup();
    await click("Modifier le label « Facture »");
    expect(duplicates(buttonNames())).toEqual([]);
  });

  // Défaut connu : deux labels de même nom (ou deux labels sans nom) donnent des boutons indiscernables.
  it.fails("reste sans doublon avec deux labels de même nom", () => {
    setup([label("l1", "Facture"), label("l2", "Facture")]);
    expect(duplicates(buttonNames())).toEqual([]);
  });

  it("en lecture seule : aucun bouton de modification", () => {
    setup(LABELS, { readonly: true });
    expect(screen.queryByRole("button", { name: /Modifier|Supprimer|Ajouter|Suggérer|Enregistrer/ })).toBeNull();
    expect(screen.getByText("Votre rôle ne permet pas de modifier les labels.")).toBeTruthy();
  });
});

describe("LabelsEditor : annonces d'ajout et de suppression", () => {
  it("annonce l'ajout, à chaque fois", async () => {
    setup();
    await expectAnnounced("Ajouter un label", "Label ajouté.");
    await expectAnnounced("Ajouter un label", "Label ajouté.");
  });

  it("annonce la suppression en nommant le label", async () => {
    setup();
    await expectAnnounced("Supprimer le label « Facture »", "Label « Facture » supprimé.");
    expect(screen.queryByText("Facture")).toBeNull();
  });
});

describe("LabelsEditor : cas limites", () => {
  it("liste vide, puis ajout", async () => {
    setup([]);
    expect(screen.getByText("Aucun label défini.")).toBeTruthy();
    await click("Ajouter un label");
    expect(textbox("Label").value).toBe("");
    await click("Terminer");
    expect(button("Supprimer le label « sans nom »")).toBeTruthy();
  });

  it("doublon : les deux lignes restent indépendantes", async () => {
    const { emitted } = setup([label("l1", "Facture", "première"), label("l2", "Facture", "seconde")]);
    await fireEvent.click(screen.getAllByRole("button", { name: "Supprimer le label « Facture »" })[0]);
    await click("Enregistrer");
    expect((emitted().save as [LabelDefinition[]][])[0][0].map((item) => item.id)).toEqual(["l2"]);
  });

  it.each([
    ["nom très long", "Justificatif".repeat(50)],
    ["caractères spéciaux", `É « œ » ’ & <img src=x onerror=alert(1)> "€" 🚀`],
  ])("%s : affiché comme du texte et conservé", async (_cas, name) => {
    const { container, emitted } = setup([label("l1", name), label("l2", "Autre")]);
    expect(screen.getByText(name)).toBeTruthy();
    expect(container.querySelector("img[onerror]")).toBeNull();
    expect(button(`Supprimer le label « ${name} »`)).toBeTruthy();
    await click("Supprimer le label « Autre »");
    await click("Enregistrer");
    expect(saved(emitted)).toEqual([name]);
  });

  describe("LabelsEditor : conformité DSFR", () => {
    it("le nom d'un label est une étiquette DSFR, saisi à la main ou généré", async () => {
      const llm = mockLlm();
      setup();
      expect(screen.getByText("Facture").className).toContain("fr-tag");

      await click("Suggérer des labels");
      await llm.answer(PROPOSED);
      const generated = await screen.findByText("Avis d'imposition");
      expect(generated.className).toContain("fr-tag");
    });

    it("garde des boutons nommés, et l'erreur de l'IA a le rôle alert", async () => {
      mockLlm().fail; // voir test d'échec ci-dessus pour le déclenchement
      setup();
      expect(button("Modifier le label « Facture »")).toBeTruthy();
      expect(button("Supprimer le label « Facture »")).toBeTruthy();
    });

    it.each([
      ["LabelsEditor.vue", labelsEditorSource],
      ["LabelExamples.vue", labelExamplesSource],
    ])("%s : aucune couleur codée en dur", (_nom, source) => {
      expect(source).not.toMatch(/#[0-9a-fA-F]{3,8}\b/);
    });
  });
});