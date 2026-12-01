import { beforeEach, describe, expect, it } from "vitest";
import { ref } from "vue";

import { previewRows } from "@/composables/groupPreview";
import { resetExtractionGroups, useExtractionGroups } from "@/composables/useExtractionGroups";
import type { EntityDefinition } from "@/types/analyse";

function entity(id: string, nature: "entité" | "sémantique" = "sémantique"): EntityDefinition {
  return { id, name: id, definition: "", type: "texte", nature, labelIds: [], zones: [] };
}

function setup() {
  const entities = ref([entity("nom"), entity("prenom"), entity("code", "entité")]);
  return { entities, model: useExtractionGroups(ref("a1"), entities) };
}

describe("useExtractionGroups", () => {
  beforeEach(resetExtractionGroups);

  it("range une entité dans un seul groupe, et dit quand elle passe en sémantique", () => {
    const { model } = setup();
    const first = model.addGroup();
    const second = model.addGroup();

    expect(model.addEntity(first, "nom")).toBe(false);
    model.addEntity(second, "nom");
    expect(model.addEntity(second, "code")).toBe(true);

    expect(model.groups.value.map((group) => group.fields.map((f) => f.entityId))).toEqual([["nom"], ["code"]]);
    expect(model.available.value.map((item) => item.id)).toEqual(["prenom"]);
    expect(model.groupedIds.value).toEqual(["nom", "code"]);
  });

  it("refuse un champ ou un groupe dont le nom est pris, à la création comme au renommage", () => {
    const { model } = setup();
    const first = model.addGroup();
    const second = model.addGroup();

    expect(model.createField(first, " Nom ", "texte")).toEqual({ error: "« Nom » existe déjà dans l'analyse." });
    expect(model.createField(first, "heure", "texte")).toHaveProperty("id");
    expect(model.createField(second, "Heure", "texte")).toHaveProperty("error");
    expect(model.createField(second, "  ", "texte")).toEqual({ error: "Donnez un nom au champ." });

    const field = model.groups.value[0].fields[0];
    expect(model.fieldNameError(field)).toBe("");
    model.setField(first, field.id, { name: "prenom" });
    expect(model.fieldNameError(model.groups.value[0].fields[0])).toBe("Ce nom est déjà pris dans l'analyse.");

    model.groups.value[0].name = "Infraction";
    model.groups.value[1].name = "infraction";
    expect(model.nameError(model.groups.value[1])).toBe("Un autre groupe porte déjà ce nom.");
  });

  it("modifie la définition dans le groupe, oublie une entité disparue, et rend ses entités à la liste", () => {
    const { model, entities } = setup();
    const group = model.addGroup();
    model.addEntity(group, "nom");
    model.addEntity(group, "prenom");
    model.setField(group, model.groups.value[0].fields[0].id, { definition: "Nom du requérant." });

    expect(model.groups.value[0].fields[0].definition).toBe("Nom du requérant.");
    expect(entities.value[0].definition).toBe("");
    entities.value = [entity("nom"), entity("code", "entité")];
    expect(model.fieldsOf(model.groups.value[0]).map((f) => f.name)).toEqual(["nom"]);

    model.removeGroup(group);
    expect(model.groups.value).toEqual([]);
    expect(model.groupedIds.value).toEqual([]);
  });
});

const sample = (id: string, identifies = false) => ({
  id,
  entityId: null,
  name: id,
  type: "date" as const,
  definition: "",
  identifies,
  multiple: false,
});

describe("previewRows", () => {
  it("montre un objet, ou deux dont l'un a une information absente", () => {
    expect(previewRows("unique", [sample("a")])).toEqual([["2026-02-02"]]);
    expect(previewRows("plusieurs", [sample("a", true), sample("b")])).toEqual([
      ["2026-02-02", "2026-02-02"],
      ["2026-03-14", ""],
    ]);
  });
});
