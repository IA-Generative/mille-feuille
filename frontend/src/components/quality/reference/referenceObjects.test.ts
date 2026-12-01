import { mount } from "@vue/test-utils";
import { describe, expect, it } from "vitest";

import ReferenceObjects from "@/components/quality/reference/ReferenceObjects.vue";
import { explainGroup, fieldRates } from "@/composables/objectScores";
import type { GroupObjectScore } from "@/types/referenceObjects";

const group: GroupObjectScore = {
  name: "Infraction",
  objects: { expected: 10, found: 8, missed: 2, extra: 0 },
  fields: [
    { name: "date", right: 8, misplaced: 0, extra: 0, missed: 2 },
    { name: "lieu", right: 6, misplaced: 2, extra: 0, missed: 2 },
  ],
  errors: [
    { id: "1", type: "objet manqué", object: "Infraction 3", field: null, expected: "objet", found: null, documentName: "a.pdf", page: 2 },
    { id: "2", type: "valeur mal placée", object: "Infraction 1", field: "lieu", expected: "A", found: "B", documentName: "a.pdf", page: 1 },
  ],
};

describe("mesure par objet", () => {
  it("compte une valeur mal placée contre la précision et le rappel", () => {
    expect(fieldRates(group.fields[1])).toEqual({ precision: 0.75, recall: 0.6 });
    expect(explainGroup(group).join(" ")).toBe(
      "8 objet(s) « Infraction » retrouvé(s) sur 10 attendu(s). 2 manqués, 0 en trop. 2 valeurs dans le mauvais objet, surtout « lieu » (2).",
    );
  });

  it("dit que les chiffres sont inventés et filtre les erreurs par type", async () => {
    const wrapper = mount(ReferenceObjects, { props: { groups: [group] } });
    expect(wrapper.text()).toContain("les chiffres sont inventés");
    expect(wrapper.findAll(".ro__errors li")).toHaveLength(2);

    await wrapper.find(".ro__filter select").setValue("valeur mal placée");

    expect(wrapper.findAll(".ro__errors li")).toHaveLength(1);
  });
});
