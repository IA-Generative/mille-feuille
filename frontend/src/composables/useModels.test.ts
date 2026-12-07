import { describe, expect, it } from "vitest";

import { mockApi } from "@/test/mockApi";
import { freshImport } from "@/test/singletons";

// Module neuf à chaque test : `fetched` et les listes sont des variables de module.
const load = () => freshImport(() => import("@/composables/useModels"));

describe("useModels", () => {
  it("part d'une liste vide et d'un assistModel vide", async () => {
    const { useModels } = await load();
    const { models, assistModel } = useModels();
    expect(models.value).toEqual([]);
    expect(assistModel.value).toBe("");
  });

  it("charge les identifiants des modèles", async () => {
    mockApi.get("/api/models", { models: [{ id: "a" }, { id: "b" }] });
    const { useModels } = await load();
    const { models, fetchModels } = useModels();
    await fetchModels();
    expect(models.value).toEqual(["a", "b"]);
  });

  it("n'interroge le serveur qu'une fois", async () => {
    mockApi.get("/api/models", { models: [{ id: "a" }] });
    const { useModels } = await load();
    const { fetchModels } = useModels();
    await fetchModels();
    await fetchModels();
    expect(mockApi.calls.filter((c) => c.path === "/api/models")).toHaveLength(1);
  });

  it("laisse la liste vide si le hub LLM répond 503", async () => {
    mockApi.fail("GET", "/api/models", 503, "hub non configuré");
    const { useModels } = await load();
    const { models, fetchModels } = useModels();
    await expect(fetchModels()).resolves.toBeUndefined();
    expect(models.value).toEqual([]);
  });

  it("relance une erreur qui n'est pas un ApiError", async () => {
    mockApi.get("/api/models", () => {
      throw new TypeError("réseau coupé");
    });
    const { useModels } = await load();
    await expect(useModels().fetchModels()).rejects.toBeInstanceOf(TypeError);
  });

  it("partage la liste et assistModel entre tous les appels", async () => {
    mockApi.get("/api/models", { models: [{ id: "a" }] });
    const { useModels } = await load();
    const first = useModels();
    const second = useModels();
    await first.fetchModels();
    first.assistModel.value = "gpt-x";
    expect(second.models.value).toEqual(["a"]);
    expect(second.assistModel.value).toBe("gpt-x");
  });
});