import { mount } from "@vue/test-utils";
import { describe, expect, it } from "vitest";

import PageEntities from "@/components/dossiers/viewer/PageEntities.vue";
import type { PageEntity } from "@/composables/viewerEntities";

const entity = (name: string, object?: string, state: PageEntity["state"] = "modèle"): PageEntity => ({
  id: name,
  name,
  value: name,
  origin: "IA",
  state,
  predictionId: name,
  outOfScope: false,
  boxes: [],
  passages: [],
  ...(object ? { object } : {}),
});

const entities = [entity("avocat"), entity("date", "Infraction 1"), entity("lieu", "Infraction 1", "validé"), entity("points", "Infraction 2")];

describe("valeurs rangées par objet", () => {
  it("titre chaque objet, met tout l'objet en avant et valide ce qui ne l'est pas", async () => {
    const view = mount(PageEntities, { props: { entities, selected: null, canValidate: true } });
    expect(view.findAll("h4").map((title) => title.text())).toEqual(["Hors objet", "Infraction 1", "Infraction 2"]);

    await view.findAll(".pe__header")[1].trigger("mouseenter");
    expect(view.emitted("hover")![0]).toEqual([[1, 2]]);
    const [first] = view.findAll(".pe__validate");
    expect(first.text()).toContain("Valider 1 valeur");
    await first.trigger("click");

    expect(view.emitted("validate")).toEqual([[[1]]]);
  });

  it("ne change rien sans groupe, et ne propose pas de valider sans le droit", () => {
    const plain = mount(PageEntities, { props: { entities: [entity("avocat")], selected: null, canValidate: true } });
    expect(plain.find("h4").exists()).toBe(false);

    const readOnly = mount(PageEntities, { props: { entities, selected: null } });
    expect(readOnly.find(".pe__validate").exists()).toBe(false);
  });
});
