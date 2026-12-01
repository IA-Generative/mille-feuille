import { flushPromises, mount } from "@vue/test-utils";
import { describe, expect, it, vi } from "vitest";

import ExtractionObjects from "@/components/dossiers/extraction/ExtractionObjects.vue";

const value = (text: string, page: number, outOfScope = false) => ({ value: text, page, outOfScope });

describe("ExtractionObjects", () => {
  it("affiche un tableau, signale le vide et mène à la page d'une valeur", async () => {
    const table = {
      name: "Infraction",
      single: false,
      fields: ["date", "lieu"],
      rows: [
        { number: 1, cells: [[value("2026-02-02", 3)], [value("Villefictive", 4, true)]] },
        { number: 2, cells: [[value("2026-03-14", 5)], []] },
      ],
    };
    const wrapper = mount(ExtractionObjects, { props: { table } });

    expect(wrapper.find("h4").text()).toBe("Infraction (2 objets)");
    expect(wrapper.findAll("tbody th").map((th) => th.text())).toEqual(["Infraction 1", "Infraction 2"]);
    expect(wrapper.text()).toContain("vide");
    expect(wrapper.text()).toContain("à vérifier");
    await wrapper.find('button[aria-label="date : 2026-03-14, voir page 5"]').trigger("click");
    expect(wrapper.emitted("goto")).toEqual([[5]]);
  });

  it("affiche une fiche pour un objet unique", () => {
    const table = { name: "Requérant", single: true, fields: ["nom"], rows: [{ number: 1, cells: [[value("MARTIN", 1)]] }] };
    const wrapper = mount(ExtractionObjects, { props: { table } });

    expect(wrapper.find("table").exists()).toBe(false);
    expect(wrapper.find("dl").text()).toContain("MARTIN");
  });

  it("enregistre un déplacement depuis le panneau, le dit, et rien sans droit de corriger", async () => {
    const table = {
      name: "Infraction",
      single: false,
      fields: ["date"],
      rows: [
        { number: 1, cells: [[]] },
        { number: 2, cells: [[{ ...value("2026-03-14", 5), elements: [{ id: "e1", versionId: "v1" }] }]] },
      ],
    };
    expect(mount(ExtractionObjects, { props: { table } }).text()).not.toContain("Corriger");
    const save = vi.fn(async () => [{ id: "e1", versionId: "v2" }]);
    const wrapper = mount(ExtractionObjects, { props: { table, save }, attachTo: document.body });
    const button = (text: string) => wrapper.findAll("button").find((b) => b.text() === text)!;

    await button("Corriger").trigger("click");
    await wrapper.find('button[aria-label="Corriger date : 2026-03-14"]').trigger("click");
    expect(wrapper.emitted("goto")).toBeUndefined();
    expect(document.activeElement).toBe(wrapper.find(".object-editor input").element);
    const select = wrapper.find(".object-editor select");
    await select.setValue("1");
    await select.element.closest("form")!.dispatchEvent(new Event("submit"));
    await flushPromises();

    expect(save).toHaveBeenCalledWith([{ elementId: "e1", versionId: "v1", object: 1 }]);
    expect(wrapper.find('[role="status"]').text()).toBe("Valeur déplacée : date, Infraction 2 vers Infraction 1. Enregistré.");
    wrapper.unmount();
  });

  it("demande la page d'une valeur ajoutée, par défaut celle de l'objet", async () => {
    const table = {
      name: "Infraction",
      single: false,
      fields: ["date", "lieu"],
      rows: [{ number: 1, cells: [[{ ...value("2026-03-14", 3), elements: [{ id: "e1", versionId: "v1" }] }], []] }],
    };
    const save = vi.fn(async () => [{ id: "e2", versionId: "v1" }]);
    const wrapper = mount(ExtractionObjects, { props: { table, save, pages: [1, 2, 3] } });

    await wrapper.findAll("button").find((b) => b.text() === "Corriger")!.trigger("click");
    await wrapper.find('button[aria-label="Ajouter lieu, Infraction 1"]').trigger("click");
    const select = wrapper.find<HTMLSelectElement>(".object-editor__page");
    expect(select.element.value).toBe("3");
    await select.setValue(2);
    await wrapper.find(".object-editor input").setValue("Bourg");
    await wrapper.find(".object-editor form").trigger("submit");
    await flushPromises();

    expect(save).toHaveBeenCalledWith([{ field: "lieu", value: "Bourg", object: 1, page: 2 }]);
  });
});
