import { flushPromises, mount, RouterLinkStub } from "@vue/test-utils";
import { beforeEach, describe, expect, it, vi } from "vitest";

import ReferenceObjects from "@/components/quality/reference/ReferenceObjects.vue";
import { explainGroup, fieldRates } from "@/composables/objectScores";
import type { GroupObjectScore } from "@/types/referenceObjects";

const asked: string[] = [];
vi.mock("@/utils/api", () => ({
  apiFetch: async (url: string) => {
    asked.push(url);
    const error = { type: "valeur mal placée", object: 1, field: "lieu", expected: "A", found: "dans l'objet 2" };
    const place = { dossier_id: "d1", document_id: "doc", document_name: "a.pdf", page: 3 };
    return { items: [{ ...error, ...place }], total: 1, hidden: 2 };
  },
  userMessage: (_: unknown, message: string) => message,
}));

const group: GroupObjectScore = {
  name: "Infraction",
  objects: { expected: 10, found: 8, missed: 2, extra: 0 },
  fields: [
    { name: "date", right: 8, misplaced: 0, extra: 0, missed: 2 },
    { name: "lieu", right: 6, misplaced: 2, extra: 0, missed: 2 },
  ],
  errors: 4,
};

describe("mesure par objet", () => {
  beforeEach(() => asked.splice(0));

  it("compte une valeur mal placée contre la précision et le rappel", () => {
    expect(fieldRates(group.fields[1])).toEqual({ precision: 0.75, recall: 0.6 });
    expect(explainGroup(group).join(" ")).toBe(
      "8 objet(s) « Infraction » retrouvé(s) sur 10 attendu(s). 2 manqués, 0 en trop. 2 valeurs dans le mauvais objet, surtout « lieu » (2).",
    );
  });

  it("lit les erreurs du groupe, les filtre par type et mène à leur page", async () => {
    const wrapper = mount(ReferenceObjects, {
      props: { analyseId: "a1", measureId: "m1", groups: [group] },
      global: { stubs: { RouterLink: RouterLinkStub } },
    });
    await flushPromises();

    expect(wrapper.find(".ro__errors li").text()).toContain("Infraction 1 · lieu");
    expect(wrapper.text()).toContain("2 erreur(s) dans des dossiers");
    expect(wrapper.findComponent(RouterLinkStub).props("to")).toMatchObject({ query: { document: "doc", page: "3" } });
    await wrapper.find(".ro__filter select").setValue("valeur mal placée");
    await flushPromises();

    expect(asked.at(-1)).toContain("group=Infraction");
    expect(asked.at(-1)).toContain("type=valeur+mal+plac%C3%A9e");
  });
});
