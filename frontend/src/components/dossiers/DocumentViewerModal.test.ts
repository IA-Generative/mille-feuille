import { mount } from "@vue/test-utils";
import { describe, expect, it, vi } from "vitest";
import { ref } from "vue";

import DocumentViewerModal from "./DocumentViewerModal.vue";

vi.mock("@/composables/useDossierPageImage", () => ({ useDossierPageImage: () => ({ url: ref(null) }) }));
vi.mock("@/composables/usePermissions", () => ({ usePermissions: () => ({ can: () => true }) }));
vi.mock("@/composables/useVerifiedPages", () => ({
  useVerifiedPages: () => ({
    verified: ref(new Set()),
    stale: ref(new Map()),
    busy: ref(false),
    error: ref(""),
    load: vi.fn(),
    set: vi.fn(),
  }),
}));
vi.mock("@/composables/useDossiers", () => ({ useDossiers: () => ({ fetchDossier: vi.fn() }) }));
vi.mock("@/composables/useAskedZones", () => ({
  useAskedZones: () => ({
    zones: ref([{ pageId: "p1", name: "loyer", carried: false, boxes: [{ xMin: 0, yMin: 0, xMax: 1, yMax: 0.2 }] }]),
    load: vi.fn(),
  }),
}));
vi.mock("@/composables/usePageClassifications", () => ({
  usePageClassifications: () => ({
    labels: ref(new Map([[1, [{ id: "e1", label: "Bail", method: "texte", confidence: 0.92, state: "modèle" }]]])),
    elements: ref([]),
    analysis: ref(null),
    error: ref(""),
    load: vi.fn(),
  }),
}));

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

  it("montre le label de la page, et dit quand elle n'en a pas", async () => {
    const view = open();
    expect(view.text()).toContain("Bail");
    expect(view.text()).toContain("92 %");
    expect(view.find("option").text()).toBe("Page 1 — Bail");
    await view.findAll("button").find((b) => b.text() === "Suivante")!.trigger("click");
    expect(view.text()).toContain("Page non classée.");
  });

  it("propose les zones demandées sur les seules pages qui en ont", async () => {
    const view = open();
    expect(view.text()).toContain("Zones demandées");
    await view.findAll("button").find((b) => b.text() === "Suivante")!.trigger("click");
    expect(view.text()).not.toContain("Zones demandées");
  });

  it("passe à la page suivante et dit qu'elle n'a pas de texte", async () => {
    const view = open();
    await view.findAll("button").find((b) => b.text() === "Suivante")!.trigger("click");
    expect(view.text()).toContain("Aucun texte extrait de cette page.");
    expect(view.text()).not.toContain("Bail signé");
  });
});

describe("DocumentViewerModal, valeurs", () => {
  const withValues = {
    ...document,
    pages: [
      {
        ...document.pages[0],
        predictions: [{ id: "a", kind: "entity", name: "date", value: "3 mai", source: "textual", boxes: [], passages: [{ start: 14, end: 19 }] }],
      },
    ],
  };

  it("montre d'abord les valeurs de la page, puis son texte à la demande", async () => {
    const view = mount(DocumentViewerModal, {
      props: { dossierId: "d1", document: withValues as any },
      global: { stubs: { AppModal: { template: "<div><slot /></div>" }, DsfrButton: true, DsfrBadge: true } },
    });
    expect(view.text()).toContain("Valeurs (1)");
    expect(view.text()).toContain("3 mai");
    expect(view.text()).toContain("non localisée");
    expect(view.text()).not.toContain("Bail signé le 3 mai");
    await view.findAll("button").find((b) => b.text() === "Texte extrait")!.trigger("click");
    expect(view.text()).toContain("Bail signé le 3 mai");
    const mark = view.find("mark");
    expect([mark.text(), mark.attributes("data-number")]).toEqual(["3 mai", "1"]);
    // Le texte n'est ni dupliqué ni augmenté des numéros.
    expect(view.find("pre").element.textContent).toBe("Bail signé le 3 mai");
  });
});

describe("DocumentViewerModal, ouverte à une page", () => {
  const at = (initialPage: number) =>
    mount(DocumentViewerModal, {
      props: { dossierId: "d1", document: document as any, initialPage },
      global: { stubs: { AppModal: { template: "<div><slot /></div>" }, DsfrButton: true, DsfrBadge: true } },
    });

  it("montre la page demandée", () => {
    expect(at(document.pages[1].pageNumber).find("select").element.value).toBe("1");
  });

  it("dit qu'une page n'existe plus et montre la première", () => {
    const view = at(99);
    expect(view.text()).toContain("La page 99 n'existe plus dans ce document.");
    expect(view.find("select").element.value).toBe("0");
  });
});
