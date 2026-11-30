import { mount } from "@vue/test-utils";
import { describe, expect, it, vi } from "vitest";
import { ref } from "vue";

import DocumentViewerModal from "./DocumentViewerModal.vue";

vi.mock("@/composables/useDossierPageImage", () => ({ useDossierPageImage: () => ({ url: ref(null) }) }));

const document = {
  id: "doc-1",
  name: "contrat.pdf",
  pages: [
    { id: "p1", pageNumber: 1, content: "Bail signé le 3 mai", hasScreenshot: false },
    { id: "p2", pageNumber: 2, content: "  ", hasScreenshot: false },
  ],
};

const open = () =>
  mount(DocumentViewerModal, {
    props: { dossierId: "d1", document: document as any },
    global: {
      stubs: {
        AppModal: { template: "<div><slot /></div>" },
        DsfrButton: { props: ["label", "disabled"], template: '<button :disabled="disabled">{{ label }}</button>' },
      },
    },
  });

describe("DocumentViewerModal", () => {
  it("montre le texte de la page et signale les pages sans texte", () => {
    const view = open();
    expect(view.text()).toContain("Bail signé le 3 mai");
    expect(view.text()).toContain("1 page(s) sans texte");
  });

  it("passe à la page suivante et dit qu'elle n'a pas de texte", async () => {
    const view = open();
    await view.findAll("button").find((b) => b.text() === "Suivante")!.trigger("click");
    expect(view.text()).toContain("Aucun texte extrait de cette page.");
    expect(view.text()).not.toContain("Bail signé");
  });
});
