import { describe, expect, it } from "vitest";
import { ref } from "vue";

import { previewRows } from "@/composables/groupPreview";
import { useExtractionGroups } from "@/composables/useExtractionGroups";
import type { EntityDefinition } from "@/types/analyse";
import type { ExtractionGroup } from "@/types/extractionGroup";

function entity(id: string, nature: "entité" | "sémantique" = "sémantique"): EntityDefinition {
  return { id, name: id, definition: "", type: "texte", nature, labelIds: [], zones: [] };
}

function setup() {
  const entities = ref([entity("nom"), entity("prenom"), entity("code", "entité")]);
  const groups = ref<ExtractionGroup[]>([]);
  return { entities, groups, model: useExtractionGroups(entities, groups) };
}

describe("useExtractionGroups", () => {
  it("range une entité dans un seul groupe et la passe en sémantique", () => {
    const { model, entities } = setup();
    const first = model.addGroup();
    const second = model.addGroup();

    expect(model.addEntity(first, "nom")).toBe(false);
    model.addEntity(second, "nom");
    expect(model.addEntity(second, "code")).toBe(true);

    expect(entities.value.map((item) => item.groupId ?? null)).toEqual([first, null, second]);
    expect(entities.value[2].nature).toBe("sémantique");
    expect(model.available.value.map((item) => item.id)).toEqual(["prenom"]);
    expect(model.groupedIds.value).toEqual(["nom", "code"]);
  });

  it("dit ce qui empêche d'enregistrer", () => {
    const { model, groups } = setup();
    const first = model.addGroup();

    expect(model.problems.value).toEqual(["Donnez un nom à chaque groupe.", "Le groupe « sans nom » n'a aucun champ."]);
    groups.value[0].name = "Requérant";
    model.addEntity(first, "nom");
    expect(model.problems.value).toEqual([]);

    expect(model.createField(first, " Prenom ", "texte")).toEqual({ error: "« Prenom » existe déjà dans l'analyse." });
    model.setField("nom", { name: "prenom" });
    expect(model.problems.value).toHaveLength(1);
  });

  it("rend à la liste les champs d'un groupe supprimé, avec ses labels", () => {
    const { model, entities, groups } = setup();
    const group = model.addGroup();
    groups.value[0].labelIds = ["requete"];
    model.addEntity(group, "nom");
    model.createField(group, "heure", "texte");

    model.removeGroup(group);

    expect(groups.value).toEqual([]);
    expect(entities.value.map((item) => item.name)).toEqual(["nom", "prenom", "code", "heure"]);
    expect(entities.value[0].labelIds).toEqual(["requete"]);
    expect(model.groupedIds.value).toEqual([]);
  });
});

describe("previewRows", () => {
  const sample = (identifies = false) => ({ type: "date" as const, identifies, multiple: false });

  it("montre un objet, ou deux dont l'un a une information absente", () => {
    expect(previewRows("unique", [sample()])).toEqual([["2026-02-02"]]);
    expect(previewRows("plusieurs", [sample(true), sample()])).toEqual([
      ["2026-02-02", "2026-02-02"],
      ["2026-03-14", ""],
    ]);
  });
});
