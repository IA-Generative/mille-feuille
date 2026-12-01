import { flushPromises, mount } from "@vue/test-utils";
import { describe, expect, it, vi } from "vitest";

import GroupBlockHelper from "@/components/admin/documentTemplates/GroupBlockHelper.vue";

const analyses: Record<string, unknown> = {
  avec: {
    extraction: {
      groups: [{ name: "Infraction", cardinality: "plusieurs" }],
      entities: [{ name: "date", group: "Infraction" }, { name: "avocat" }],
    },
  },
  sans: { extraction: { groups: [], entities: [] } },
};
vi.mock("@/utils/api", () => ({ apiFetch: async (url: string) => analyses[url.split("/").pop()!] }));

describe("bloc d'un groupe dans l'éditeur de modèle", () => {
  it("montre le texte à écrire et dit que ce n'est qu'un aperçu", async () => {
    const wrapper = mount(GroupBlockHelper, { props: { analyseId: "avec" } });
    await flushPromises();

    expect(wrapper.text()).toContain("Déclarez ensuite un champ nommé infraction");
    expect(wrapper.text()).toContain("{%tr for objet in infraction %}");
    expect(wrapper.text()).toContain("{{ objet.date }}");
    expect(wrapper.text()).not.toContain("avocat");
  });

  it("n'apparaît pas pour une analyse sans groupe", async () => {
    const wrapper = mount(GroupBlockHelper, { props: { analyseId: "sans" } });
    await flushPromises();

    expect(wrapper.find("details").exists()).toBe(false);
  });
});
