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

  it("range une entité sémantique dans un seul groupe, jamais une entité simple", () => {
    const { model } = setup();
    const first = model.addGroup();
    const second = model.addGroup();

    model.addEntity(first, "nom");
    model.addEntity(second, "nom");
    model.addEntity(second, "code");

    expect(model.groups.value.map((group) => group.fields.map((f) => f.entityId))).toEqual([["nom"], []]);
    expect(model.available.value.map((item) => item.id)).toEqual(["prenom"]);
    expect(model.simpleCount.value).toBe(1);
  });

  it("refuse un champ ou un groupe dont le nom est pris", () => {
    const { model } = setup();
    const first = model.addGroup();
    const second = model.addGroup();

    expect(model.createField(first, " Nom ", "texte")).toBe("« Nom » existe déjà dans l'analyse.");
    expect(model.createField(first, "heure", "texte")).toBeNull();
    expect(model.createField(second, "Heure", "texte")).toContain("existe déjà");
    expect(model.createField(second, "  ", "texte")).toBe("Donnez un nom au champ.");

    model.groups.value[0].name = "Infraction";
    model.groups.value[1].name = "infraction";
    expect(model.nameError(model.groups.value[1])).toBe("Un autre groupe porte déjà ce nom.");
  });

  it("suit l'entité renommée et oublie l'entité supprimée ; supprimer le groupe garde les entités", () => {
    const { model, entities } = setup();
    const group = model.addGroup();
    model.addEntity(group, "nom");
    model.addEntity(group, "prenom");

    entities.value = [{ ...entity("nom"), name: "nom_requerant" }, entity("code", "entité")];
    expect(model.fieldsOf(model.groups.value[0]).map((f) => f.name)).toEqual(["nom_requerant"]);

    model.removeGroup(group);
    expect(model.groups.value).toEqual([]);
    expect(entities.value).toHaveLength(2);
    expect(model.groupNames.value).toEqual({});
  });
});

describe("previewRows", () => {
  const field = (id: string, identifies = false) => ({
    id,
    entityId: null,
    name: id,
    type: "date" as const,
    identifies,
    multiple: false,
  });

  it("montre un objet, ou deux dont l'un a une information absente", () => {
    expect(previewRows("unique", [field("a")])).toEqual([["2026-02-02"]]);
    expect(previewRows("plusieurs", [field("a", true), field("b")])).toEqual([
      ["2026-02-02", "2026-02-02"],
      ["2026-03-14", ""],
    ]);
  });
});
