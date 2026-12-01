import { mount } from "@vue/test-utils";
import { describe, expect, it } from "vitest";

import ObjectsValueTable from "@/components/documents/ObjectsValueTable.vue";
import { textToValue, valueToText, type ObjectsValue } from "@/types/documentDraft";

const value: ObjectsValue = {
  single: false,
  columns: [
    { key: "date", label: "date" },
    { key: "lieu", label: "lieu" },
  ],
  rows: [{ date: "2026-02-02", lieu: "" }],
};

describe("tableau d'objets d'un champ", () => {
  it("se lit, avec les cases vides dites, et passe tel quel par l'éditeur", () => {
    const wrapper = mount(ObjectsValueTable, { props: { value, label: "Infractions" } });

    expect(wrapper.find("input").exists()).toBe(false);
    expect(wrapper.text()).toContain("vide");
    expect(textToValue(valueToText(value, "objects"), "objects")).toEqual(value);
  });

  it("corrige une case, ajoute et retire une ligne sans changer les colonnes", async () => {
    const wrapper = mount(ObjectsValueTable, { props: { value, label: "Infractions", editable: true } });

    await wrapper.find('input[aria-label="lieu, ligne 1"]').setValue("Bourg");
    expect((wrapper.emitted("change")![0][0] as ObjectsValue).rows).toEqual([{ date: "2026-02-02", lieu: "Bourg" }]);
    await wrapper
      .findAll("button")
      .find((button) => button.text() === "Ajouter une ligne")!
      .trigger("click");
    expect((wrapper.emitted("change")![1][0] as ObjectsValue).rows).toHaveLength(2);
    expect((wrapper.emitted("change")![1][0] as ObjectsValue).columns).toEqual(value.columns);
  });
});
