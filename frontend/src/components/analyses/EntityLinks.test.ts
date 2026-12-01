import { mount } from "@vue/test-utils";
import { describe, expect, it } from "vitest";
import { reactive } from "vue";

import EntityLinks from "@/components/analyses/EntityLinks.vue";
import type { EntityDefinition } from "@/types/analyse";

function entity(id: string, name = id): EntityDefinition {
  return { id, name, definition: "", type: "texte", nature: "sémantique", labelIds: [], zones: [] };
}

describe("EntityLinks", () => {
  it("ajoute puis retire un lien, et l'annonce", async () => {
    const entities = reactive([entity("nom"), entity("avocat"), entity("vide", "")]);
    const wrapper = mount(EntityLinks, { props: { entity: entities[0], entities } });
    // Ni elle-même ni une entité sans nom.
    expect(wrapper.findAll("option").map((option) => option.text())).toEqual(["Lier à une autre entité…", "avocat"]);

    await wrapper.find("select").setValue("avocat");
    expect(entities[1].linkedIds).toEqual(["nom"]);
    expect(wrapper.find('[role="status"]').text()).toBe("Liée à « avocat ».");

    await wrapper.find('button[aria-label="Retirer le lien avec « avocat »"]').trigger("click");
    expect(entities[1].linkedIds).toEqual([]);
    expect(wrapper.find('[role="status"]').text()).toBe("Lien avec « avocat » retiré.");
  });
});
