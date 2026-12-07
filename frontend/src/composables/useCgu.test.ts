import { describe, expect, it } from "vitest";

import { mockApi } from "@/test/mockApi";
import { freshImport } from "@/test/singletons";

// Module neuf à chaque test : acceptanceStatus et acceptanceLoading vivent au niveau du module.
const load = () => freshImport(() => import("@/composables/useCgu"));

const API_CGU = { id: "c1", content: "Texte", version: 3, published_at: "2026-01-10T08:00:00Z" };
const API_ADMIN = {
  id: "c1", content: "Texte", version: 3, is_active: true,
  published_at: "2026-01-10T08:00:00Z", created_by: "admin@x.fr", created_at: "2026-01-09T08:00:00Z",
};
const CGU = { id: "c1", content: "Texte", version: 3, publishedAt: "2026-01-10T08:00:00Z" };
const ADMIN = {
  id: "c1", content: "Texte", version: 3, isActive: true,
  publishedAt: "2026-01-10T08:00:00Z", createdBy: "admin@x.fr", createdAt: "2026-01-09T08:00:00Z",
};

describe("useCgu : état partagé", () => {
  it("part d'un statut « accepté, sans CGU » et sans chargement", async () => {
    const { useCgu } = await load();
    const { acceptanceStatus, acceptanceLoading, versions } = useCgu();
    expect(acceptanceStatus.value).toEqual({ accepted: true, cgu: null });
    expect(acceptanceLoading.value).toBe(false);
    expect(versions.value).toEqual([]);
  });

  it("partage le statut et le chargement entre tous les appels", async () => {
    const { useCgu } = await load();
    const a = useCgu();
    const b = useCgu();
    expect(a.acceptanceStatus).toBe(b.acceptanceStatus);
    expect(a.acceptanceLoading).toBe(b.acceptanceLoading);
  });
});

describe("useCgu : fetchAcceptanceStatus", () => {
  it("convertit la réponse en camelCase et met à jour l'état partagé", async () => {
    mockApi.get("/api/cgu/acceptance", { accepted: false, cgu: API_CGU });
    const { useCgu } = await load();
    const { acceptanceStatus, fetchAcceptanceStatus } = useCgu();

    const result = await fetchAcceptanceStatus();

    expect(result).toEqual({ accepted: false, cgu: CGU });
    expect(acceptanceStatus.value).toEqual({ accepted: false, cgu: CGU });
  });

  it("garde cgu à null quand aucune version n'est active", async () => {
    mockApi.get("/api/cgu/acceptance", { accepted: true, cgu: null });
    const { useCgu } = await load();
    const { acceptanceStatus, fetchAcceptanceStatus } = useCgu();
    await fetchAcceptanceStatus();
    expect(acceptanceStatus.value).toEqual({ accepted: true, cgu: null });
  });

  it("passe acceptanceLoading à true pendant l'appel, puis à false", async () => {
    let release!: (value: unknown) => void;
    const gate = new Promise((resolve) => (release = resolve));
    mockApi.get("/api/cgu/acceptance", () => gate);
    const { useCgu } = await load();
    const { acceptanceLoading, fetchAcceptanceStatus } = useCgu();

    const pending = fetchAcceptanceStatus();
    expect(acceptanceLoading.value).toBe(true);
    release({ accepted: true, cgu: null });
    await pending;

    expect(acceptanceLoading.value).toBe(false);
  });

  it("relance l'erreur, repasse acceptanceLoading à false et ne touche pas au statut", async () => {
    mockApi.fail("GET", "/api/cgu/acceptance", 500, "Boom");
    const { useCgu } = await load();
    const { acceptanceStatus, acceptanceLoading, fetchAcceptanceStatus } = useCgu();

    await expect(fetchAcceptanceStatus()).rejects.toMatchObject({ status: 500 });

    expect(acceptanceLoading.value).toBe(false);
    expect(acceptanceStatus.value).toEqual({ accepted: true, cgu: null });
  });
});

describe("useCgu : acceptCgu", () => {
  it("envoie un POST et met à jour l'état partagé", async () => {
    mockApi.post("/api/cgu/acceptance", { accepted: true, cgu: API_CGU });
    const { useCgu } = await load();
    const a = useCgu();
    const b = useCgu();

    const result = await a.acceptCgu();

    expect(mockApi.calls).toEqual([{ method: "POST", path: "/api/cgu/acceptance", body: undefined }]);
    expect(result).toEqual({ accepted: true, cgu: CGU });
    expect(b.acceptanceStatus.value).toEqual({ accepted: true, cgu: CGU });
  });

  it("relance l'erreur sans modifier le statut", async () => {
    mockApi.fail("POST", "/api/cgu/acceptance", 403, "Forbidden");
    const { useCgu } = await load();
    const { acceptanceStatus, acceptCgu } = useCgu();
    await expect(acceptCgu()).rejects.toMatchObject({ status: 403 });
    expect(acceptanceStatus.value).toEqual({ accepted: true, cgu: null });
  });
});

describe("useCgu : fetchActive", () => {
  it("renvoie la version active convertie en camelCase", async () => {
    mockApi.get("/api/cgu", API_CGU);
    const { useCgu } = await load();
    await expect(useCgu().fetchActive()).resolves.toEqual(CGU);
  });

  it("renvoie null quand il n'y a pas de version active (404)", async () => {
    mockApi.fail("GET", "/api/cgu", 404, "Not Found");
    const { useCgu } = await load();
    await expect(useCgu().fetchActive()).resolves.toBeNull();
  });

  it("relance les autres erreurs HTTP", async () => {
    mockApi.fail("GET", "/api/cgu", 500, "Boom");
    const { useCgu } = await load();
    await expect(useCgu().fetchActive()).rejects.toMatchObject({ status: 500 });
  });

  it("relance une erreur sans statut (réseau)", async () => {
    mockApi.get("/api/cgu", () => {
      throw new TypeError("réseau coupé");
    });
    const { useCgu } = await load();
    await expect(useCgu().fetchActive()).rejects.toBeInstanceOf(TypeError);
  });
});

describe("useCgu : administration", () => {
  it("fetchVersions convertit chaque version et remplit versions", async () => {
    mockApi.get("/api/admin/cgu/versions", [API_ADMIN]);
    const { useCgu } = await load();
    const { versions, fetchVersions } = useCgu();

    const result = await fetchVersions();

    expect(result).toEqual([ADMIN]);
    expect(versions.value).toEqual([ADMIN]);
  });

  it("createVersion envoie le contenu en POST et renvoie la version convertie", async () => {
    mockApi.post("/api/admin/cgu", API_ADMIN);
    const { useCgu } = await load();

    await expect(useCgu().createVersion("Texte")).resolves.toEqual(ADMIN);

    expect(mockApi.calls).toEqual([{ method: "POST", path: "/api/admin/cgu", body: { content: "Texte" } }]);
  });

  it("updateVersion envoie le contenu en PATCH sur la bonne version", async () => {
    mockApi.on("PATCH", "/api/admin/cgu/c1", API_ADMIN);
    const { useCgu } = await load();

    await expect(useCgu().updateVersion("c1", "Nouveau")).resolves.toEqual(ADMIN);

    expect(mockApi.calls).toEqual([{ method: "PATCH", path: "/api/admin/cgu/c1", body: { content: "Nouveau" } }]);
  });

  it("activateVersion envoie un POST sur /activate", async () => {
    mockApi.post("/api/admin/cgu/c1/activate", API_ADMIN);
    const { useCgu } = await load();

    await expect(useCgu().activateVersion("c1")).resolves.toEqual(ADMIN);

    expect(mockApi.calls).toEqual([{ method: "POST", path: "/api/admin/cgu/c1/activate", body: undefined }]);
  });
});