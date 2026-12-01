import { mount } from "@vue/test-utils";
import { describe, expect, it } from "vitest";

import AddValueForm from "./AddValueForm.vue";

const open = () =>
  mount(AddValueForm, {
    props: {
      entities: [{ id: "e1", name: "loyer" }, { id: "e2", name: "caution" }],
      initialValue: "800 euros",
      fromText: true,
      hasZone: false,
      zoneAvailable: true,
      busy: false,
    },
  });

describe("ajout d'une valeur", () => {
  it("part du texte sélectionné et attend le choix de l'entité", async () => {
    const view = open();
    expect(view.find("input").element.value).toBe("800 euros");
    await view.find("form").trigger("submit");
    expect(view.emitted("save")).toBeUndefined();
    await view.find("select").setValue("e2");
    await view.find("form").trigger("submit");
    expect(view.emitted("save")).toEqual([["e2", "800 euros"]]);
  });

  it("demande l'objet d'un champ de groupe répété, avec de quoi le reconnaître", async () => {
    const view = open();
    await view.setProps({
      objects: { e1: { group: "Bail", objects: [{ number: 1, summary: "rue A" }], next: 2 } },
    });
    await view.find("#av-entity").setValue("e1");
    expect(view.find("#av-object").text()).toContain("Bail 1 — rue A");
    await view.find("form").trigger("submit");
    expect(view.emitted("save")).toBeUndefined();

    await view.find("#av-object").setValue(2);
    await view.find("form").trigger("submit");

    expect(view.emitted("save")).toEqual([["e1", "800 euros", 2]]);
  });

  it("prend le premier objet quand le document n'en a aucun, et rien pour une entité hors groupe", async () => {
    const view = open();
    await view.setProps({ objects: { e1: { group: "Bail", objects: [], next: 1 } } });
    await view.find("#av-entity").setValue("e1");
    await view.find("form").trigger("submit");
    await view.find("#av-entity").setValue("e2");
    await view.find("form").trigger("submit");

    expect(view.emitted("save")).toEqual([
      ["e1", "800 euros", 1],
      ["e2", "800 euros"],
    ]);
  });
});
