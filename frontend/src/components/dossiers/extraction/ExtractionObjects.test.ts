import { mount } from "@vue/test-utils";
import { describe, expect, it } from "vitest";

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
});
