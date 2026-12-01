import { mount } from "@vue/test-utils";
import { beforeEach, describe, expect, it } from "vitest";
import { defineComponent, h, ref } from "vue";

import ExtractionGroups from "@/components/analyses/ExtractionGroups.vue";
import { resetExtractionGroups, useExtractionGroups } from "@/composables/useExtractionGroups";
import type { EntityDefinition } from "@/types/analyse";

const entities: EntityDefinition[] = [
  { id: "date", name: "date_infraction", definition: "", type: "date", nature: "sémantique", labelIds: [], zones: [] },
];

function mountGroups() {
  const Host = defineComponent({
    setup() {
      const model = useExtractionGroups(ref("a1"), ref(entities));
      return () => h(ExtractionGroups, { model, labels: [] });
    },
  });
  return mount(Host);
}

const click = (wrapper: ReturnType<typeof mountGroups>, text: string) =>
  wrapper
    .findAll("button")
    .find((button) => button.text() === text)!
    .trigger("click");

describe("ExtractionGroups", () => {
  beforeEach(resetExtractionGroups);

  it("crée un groupe répété, y range une entité et montre le résultat attendu", async () => {
    const wrapper = mountGroups();
    expect(wrapper.text()).toContain("ne sont pas encore enregistrés");

    await click(wrapper, "Nouveau groupe");
    await wrapper.find('input[value="plusieurs"]').setValue();
    await wrapper.find(".group-fields__add select").setValue("date");

    expect(wrapper.text()).toContain("Aucun champ n'identifie l'objet");
    expect(wrapper.findAll("tbody tr")).toHaveLength(2);
    expect(wrapper.find('[role="status"]').text()).toBe("« date_infraction » est ajoutée au groupe.");
    expect(wrapper.text()).toContain("sans définition");
  });

  it("ouvre un champ créé pour écrire sa définition", async () => {
    const wrapper = mountGroups();
    await click(wrapper, "Nouveau groupe");

    await wrapper.find(".group-fields__create input").setValue("heure");
    await wrapper.find(".group-fields__create").trigger("submit");
    expect(wrapper.find(".group-fields__name").attributes("aria-expanded")).toBe("true");
    await wrapper.find(".group-fields__detail textarea").setValue("Heure de l'infraction.");

    expect(wrapper.text()).not.toContain("sans définition");
  });

  it("demande confirmation avant de supprimer un groupe", async () => {
    const wrapper = mountGroups();
    await click(wrapper, "Nouveau groupe");

    await wrapper.find('button[title="Supprimer le groupe « (sans nom) »"], button[aria-label="Supprimer le groupe « (sans nom) »"]').trigger("click");
    expect(wrapper.text()).toContain("Ses entités reviennent dans la liste");
    await click(wrapper, "Supprimer le groupe");

    expect(wrapper.text()).toContain("Aucun groupe.");
  });
});
