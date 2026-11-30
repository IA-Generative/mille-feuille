import { flushPromises, mount } from "@vue/test-utils";
import { describe, expect, it, vi } from "vitest";

import ExampleMatch from "./ExampleMatch.vue";

const apiFetch = vi.fn();
vi.mock("@/utils/api", () => ({ API_BASE_URL: "", apiFetch: (path: string) => apiFetch(path) }));

const open = () => mount(ExampleMatch, { props: { analyseId: "a", labelId: "l", exampleId: "x", pageNumber: 2 } });

describe("page d'exemple reconnue", () => {
  it("nomme l'exemple et la page", async () => {
    apiFetch.mockResolvedValueOnce([{ id: "x", name: "bail.pdf" }]);
    vi.stubGlobal("fetch", vi.fn(async () => ({ ok: false })));
    const view = open();
    await flushPromises();
    expect(view.text()).toContain("Reconnue comme « bail.pdf », page 2");
  });

  it("dit qu'un exemple supprimé n'est plus disponible, sans erreur", async () => {
    apiFetch.mockResolvedValueOnce([]);
    const view = open();
    await flushPromises();
    expect(view.text()).toContain("n'est plus disponible");
  });
});
