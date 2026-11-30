import { beforeEach, describe, expect, it, vi } from "vitest";
import { nextTick, reactive, ref } from "vue";

import { useViewerFromUrl } from "./useViewerFromUrl";

const route = reactive({ query: {} as Record<string, string> });
const replace = vi.fn(async ({ query }: { query: Record<string, string> }) => {
  route.query = query;
});
vi.mock("vue-router", () => ({ useRoute: () => route, useRouter: () => ({ replace }) }));

const dossier = ref<any>();

describe("liseuse ouverte par l'adresse", () => {
  beforeEach(() => {
    dossier.value = undefined;
    replace.mockClear();
  });

  it("ouvre le document et la page demandés une fois le dossier chargé, puis nettoie l'adresse", async () => {
    route.query = { document: "d1", page: "3", autre: "x" };
    const viewer = useViewerFromUrl(() => dossier.value);
    expect([viewer.document.value, viewer.missing.value]).toEqual([undefined, false]);

    dossier.value = { documents: [{ id: "d1" }] };
    expect([viewer.document.value?.id, viewer.page.value]).toEqual(["d1", 3]);

    await viewer.close();
    expect(replace).toHaveBeenCalledWith({ query: { autre: "x" } });
    expect(viewer.document.value).toBeUndefined();
  });

  it("signale un document qui n'est plus dans le dossier", () => {
    route.query = { document: "parti" };
    dossier.value = { documents: [{ id: "d1" }] };
    const viewer = useViewerFromUrl(() => dossier.value);
    expect([viewer.document.value, viewer.missing.value]).toEqual([undefined, true]);
  });

  it("ouvert depuis la liste, ne touche pas à l'adresse", async () => {
    route.query = {};
    dossier.value = { documents: [{ id: "d1" }] };
    const viewer = useViewerFromUrl(() => dossier.value);
    viewer.open("d1");
    await nextTick();
    expect(viewer.document.value?.id).toBe("d1");
    await viewer.close();
    expect(replace).not.toHaveBeenCalled();
  });
});
