import { fireEvent, render, screen } from "@testing-library/vue";
import { beforeEach, describe, expect, it, vi } from "vitest";
import { nextTick } from "vue";

import EntitiesEditor from "@/components/analyses/EntitiesEditor.vue";
import { announcements, button, buttonNames, click, duplicates, expectAnnounced, mockLlm, textbox, writes } from "@/test/listEditor";
import { mockApi } from "@/test/mockApi";
import type { EntityDefinition } from "@/types/analyse";

const entity = (id: string, name: string, definition = ""): EntityDefinition => ({
  id, name, definition, type: "texte", nature: "sémantique", labelIds: [], zones: [],
});
const ENTITIES = [entity("e1", "Montant", "Total à payer"), entity("e2", "Échéance")];
const PROPOSED = [{ name: "Adresse", definition: "Adresse postale", type: "texte", nature: "entité" }];

beforeEach(() => {
  mockApi.get("/api/models", { models: [] }); // sélecteur de modèle du bouton d'aide
});

const setup = (entities = ENTITIES, props: Record<string, unknown> = {}) =>
  render(EntitiesEditor, { props: { entities, versions: [], ...props } });

const saved = (emitted: () => Record<string, unknown[]>) =>
  (emitted().save as [EntityDefinition[]][])[0][0].map((item) => item.name);

describe("EntitiesEditor : suggestion", () => {
  it("remplace le brouillon", async () => {
    const llm = mockLlm();
    const { emitted } = setup();
    await click("Suggérer des entités");
    await llm.answer(PROPOSED);

    await vi.waitFor(() => expect(screen.getByText("Adresse")).toBeTruthy());
    expect(screen.queryByText("Montant")).toBeNull();
    expect(screen.queryByText("Échéance")).toBeNull();
    await click("Enregistrer");
    expect(saved(emitted)).toEqual(["Adresse"]);
  });

  it("annonce la génération puis la proposition", async () => {
    const llm = mockLlm();
    setup();
    await click("Suggérer des entités");
    await nextTick();
    expect(announcements()).toContain("Génération en cours…");

    await llm.answer(PROPOSED);
    await vi.waitFor(() => expect(announcements()).toContain("Liste proposée : vérifiez-la, puis enregistrez."));
  });

  it("en échec : alerte, annonce vidée, liste conservée", async () => {
    const alert = vi.fn();
    vi.stubGlobal("alert", alert);
    const llm = mockLlm();
    setup();
    await click("Suggérer des entités");
    await llm.fail(new Error("Hub indisponible"));

    await vi.waitFor(() => expect(alert).toHaveBeenCalledWith("Hub indisponible"));
    await nextTick();
    expect(announcements()).toEqual([]);
    expect(screen.getByText("Montant")).toBeTruthy();
  });

  it("propose définition, type et nature pour une entité", async () => {
    mockApi.post("/api/llm/complete", { content: '{"definition":"Date limite","type":"date","nature":"entité"}' });
    const { emitted } = setup();
    await click("Modifier l'entité « Échéance »");
    await click("Suggérer une définition");
    await vi.waitFor(() => expect(textbox(/^Définition/).value).toBe("Date limite"));
    await click("Enregistrer");
    expect((emitted().save as [EntityDefinition[]][])[0][0][1]).toMatchObject({ type: "date", nature: "entité" });
  });

  it("en échec sur une définition : alerte, champ inchangé", async () => {
    const alert = vi.fn();
    vi.stubGlobal("alert", alert);
    mockApi.fail("POST", "/api/llm/complete", 503, "hub non configuré");
    setup();
    await click("Modifier l'entité « Montant »");
    await click("Suggérer une définition");
    await vi.waitFor(() => expect(alert).toHaveBeenCalledWith("hub non configuré"));
    expect(textbox(/^Définition/).value).toBe("Total à payer");
  });
});

describe("EntitiesEditor : « Terminer » et « Enregistrer »", () => {
  it("« Terminer » ferme le formulaire sans rien écrire", async () => {
    const { emitted } = setup();
    await click("Modifier l'entité « Montant »");
    await fireEvent.update(textbox(/^Entité/), "Montant TTC");
    await click("Terminer");

    expect(screen.getByText("Montant TTC")).toBeTruthy();
    expect(writes()).toEqual([]);
    expect(emitted().save).toBeUndefined(); // c'est le parent qui écrit, sur cet événement
    expect(button("Enregistrer").disabled).toBe(false);
  });

  it("« Enregistrer » n'est actif qu'après modification et relit une annonce identique", async () => {
    setup();
    expect(button("Enregistrer").disabled).toBe(true);
    await click("Supprimer l'entité « Échéance »");
    for (let i = 0; i < 2; i++) await expectAnnounced("Enregistrer", "Entités enregistrées.");
  });

  it("des props mises à jour remplacent le brouillon", async () => {
    const { rerender } = setup();
    await click("Modifier l'entité « Montant »");
    await rerender({ entities: [entity("e3", "Référence")] });
    expect(screen.getByText("Référence")).toBeTruthy();
    expect(screen.queryByRole("button", { name: "Terminer" })).toBeNull();
    expect(button("Enregistrer").disabled).toBe(true);
  });
});

describe("EntitiesEditor : noms accessibles des boutons", () => {
  it("chaque bouton de ligne nomme son entité, sans doublon", () => {
    setup();
    const names = buttonNames();
    for (const { name } of ENTITIES) {
      expect(names).toContain(`Modifier l'entité « ${name} »`);
      expect(names).toContain(`Supprimer l'entité « ${name} »`);
    }
    expect(duplicates(names)).toEqual([]);
  });

  it("reste sans doublon quand un formulaire est ouvert", async () => {
    setup();
    await click("Modifier l'entité « Montant »");
    expect(duplicates(buttonNames())).toEqual([]);
  });

  // Défaut connu : deux entités de même nom (ou deux entités sans nom) donnent des boutons indiscernables.
  it.fails("reste sans doublon avec deux entités de même nom", () => {
    setup([entity("e1", "Montant"), entity("e2", "Montant")]);
    expect(duplicates(buttonNames())).toEqual([]);
  });

  it("en lecture seule : aucun bouton de modification", () => {
    setup(ENTITIES, { readonly: true });
    expect(screen.queryByRole("button", { name: /Modifier|Supprimer|Ajouter|Suggérer|Enregistrer/ })).toBeNull();
    expect(screen.getByText("Votre rôle ne permet pas de modifier les entités.")).toBeTruthy();
  });
});

describe("EntitiesEditor : annonces d'ajout et de suppression", () => {
  it("annonce l'ajout, à chaque fois", async () => {
    setup();
    await expectAnnounced("Ajouter une entité", "Entité ajoutée.");
    await expectAnnounced("Ajouter une entité", "Entité ajoutée.");
  });

  it("annonce la suppression en nommant l'entité", async () => {
    setup();
    await expectAnnounced("Supprimer l'entité « Montant »", "Entité « Montant » supprimée.");
    expect(screen.queryByText("Montant")).toBeNull();
  });
});

describe("EntitiesEditor : cas limites", () => {
  it("liste vide, puis ajout", async () => {
    setup([]);
    expect(screen.getByText("Aucune entité définie.")).toBeTruthy();
    await click("Ajouter une entité");
    expect(textbox(/^Entité/).value).toBe("");
    await click("Terminer");
    expect(button("Supprimer l'entité « sans nom »")).toBeTruthy();
  });

  it("doublon : les deux lignes restent indépendantes", async () => {
    const { emitted } = setup([entity("e1", "Montant", "premier"), entity("e2", "Montant", "second")]);
    await fireEvent.click(screen.getAllByRole("button", { name: "Supprimer l'entité « Montant »" })[0]);
    await click("Enregistrer");
    expect((emitted().save as [EntityDefinition[]][])[0][0].map((item) => item.id)).toEqual(["e2"]);
  });

  it("doublon avec des groupes : message d'erreur et enregistrement bloqué", async () => {
    const group = { id: "g1", name: "Requérant", instructions: "", cardinality: "unique", labelIds: [], zones: [] };
    setup([{ ...entity("e0", "Nom"), groupId: "g1" }, entity("e1", "Montant"), entity("e2", "montant")], { groups: [group] });
    expect(screen.getByRole("alert").textContent).toContain("différent des autres");
    expect(button("Enregistrer").disabled).toBe(true);
  });

  it.each([
    ["nom très long", "Référence".repeat(50)],
    ["caractères spéciaux", `É « œ » ’ & <img src=x onerror=alert(1)> "€" 🚀`],
  ])("%s : affiché comme du texte et conservé", async (_cas, name) => {
    const { container, emitted } = setup([entity("e1", name), entity("e2", "Autre")]);
    expect(screen.getByText(name)).toBeTruthy();
    expect(container.querySelector("img[onerror]")).toBeNull();
    expect(button(`Supprimer l'entité « ${name} »`)).toBeTruthy();
    await click("Supprimer l'entité « Autre »");
    await click("Enregistrer");
    expect(saved(emitted)).toEqual([name]);
  });
});