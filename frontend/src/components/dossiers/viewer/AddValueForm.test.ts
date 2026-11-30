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
});
