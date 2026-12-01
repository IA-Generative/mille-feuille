import { flushPromises, mount } from "@vue/test-utils";
import { describe, expect, it, vi } from "vitest";

import EntitiesEditor from "@/components/analyses/EntitiesEditor.vue";
import type { EntityDefinition } from "@/types/analyse";

vi.mock("@/composables/useLlmAssist", () => ({
  suggestEntities: async () => [
    { name: "Nom", definition: "", type: "texte", nature: "sémantique" },
    { name: "ville", definition: "", type: "texte", nature: "sémantique" },
  ],
  suggestEntityDefinition: async () => ({}),
}));

const entity = (id: string): EntityDefinition => ({
  id,
  name: id,
  definition: "",
  type: "texte",
  nature: "sémantique",
  labelIds: [],
  zones: [],
});

describe("EntitiesEditor et groupes", () => {
  it("masque les entités groupées sans les retirer de ce qui est enregistré", async () => {
    const wrapper = mount(EntitiesEditor, {
      props: { entities: [entity("nom"), entity("date")], versions: [], groupedIds: ["nom"] },
      global: { stubs: { LlmAssistButton: true, VersionHistory: true } },
    });

    expect(wrapper.findAll(".entities-editor__name").map((name) => name.find("span").text())).toEqual(["date"]);
    expect(wrapper.text()).toContain("1 entité est rangée dans les groupes");

    await wrapper.find('button[title="Supprimer l\'entité « date »"], button[aria-label="Supprimer l\'entité « date »"]').trigger("click");
    await wrapper
      .findAll("button")
      .find((button) => button.text() === "Enregistrer")!
      .trigger("click");

    expect((wrapper.emitted("save")![0][0] as EntityDefinition[]).map((e) => e.id)).toEqual(["nom"]);
  });

  it("garde les entités groupées quand une proposition remplace la liste", async () => {
    const wrapper = mount(EntitiesEditor, {
      props: { entities: [entity("nom"), entity("date")], versions: [], groupedIds: ["nom"] },
      global: {
        stubs: {
          VersionHistory: true,
          LlmAssistButton: { template: `<button class="suggest" @click="$emit('click', null)">Suggérer</button>` },
        },
      },
    });

    await wrapper.find(".suggest").trigger("click");
    await flushPromises();
    await wrapper
      .findAll("button")
      .find((button) => button.text() === "Enregistrer")!
      .trigger("click");

    expect((wrapper.emitted("save")![0][0] as EntityDefinition[]).map((e) => e.name)).toEqual(["nom", "ville"]);
  });
});
