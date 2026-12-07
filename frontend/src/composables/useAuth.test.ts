import { describe, expect, it, vi } from "vitest";

import { mockApi } from "@/test/mockApi";
import { freshImport } from "@/test/singletons";

// Module neuf à chaque test : profile et loading vivent au niveau du module.
const load = () => freshImport(() => import("@/composables/useAuth"));

/** Réponse brute de /api/auth/me : l'API parle en snake_case. */
const RAW = {
  user_id: "u1", email: "jean@x.fr", first_name: "Jean", last_name: "Dupont",
  roles: ["user"], is_admin: false, groups: ["g1", "g2"],
};
const API_BASE = import.meta.env.VITE_API_BASE_URL ?? "";

/** Charge le module, répond au /me et connecte la personne. */
async function signIn(raw: Record<string, unknown> = RAW) {
  mockApi.get("/api/auth/me", raw);
  const { useAuth } = await load();
  const auth = useAuth();
  await auth.fetchProfile();
  return auth;
}

describe("useAuth : état initial", () => {
  it("n'est ni connecté ni administrateur, sans nom ni chargement", async () => {
    const { useAuth } = await load();
    const auth = useAuth();
    expect(auth.profile.value).toBeNull();
    expect(auth.isAuthenticated.value).toBe(false);
    expect(auth.isAdmin.value).toBe(false);
    expect(auth.userName.value).toBe("");
    expect(auth.loading.value).toBe(false);
  });
});

describe("useAuth : fetchProfile", () => {
  it("convertit le snake_case de l'API en camelCase", async () => {
    const { profile, isAuthenticated } = await signIn();
    expect(profile.value).toEqual({
      userId: "u1", email: "jean@x.fr", firstName: "Jean", lastName: "Dupont",
      roles: ["user"], isAdmin: false, groups: ["g1", "g2"],
    });
    expect(isAuthenticated.value).toBe(true);
  });

  it("donne groups = [] quand l'API ne renvoie pas le champ", async () => {
    const { groups: _omitted, ...withoutGroups } = RAW;
    const { profile } = await signIn(withoutGroups);
    expect(profile.value?.groups).toEqual([]);
  });

  it("garde un profil null, sans lever d'erreur, sur un 401", async () => {
    mockApi.fail("GET", "/api/auth/me", 401, "Not authenticated");
    const { useAuth } = await load();
    const { fetchProfile, profile, isAuthenticated, loading } = useAuth();

    await expect(fetchProfile()).resolves.toBeUndefined();

    expect(profile.value).toBeNull();
    expect(isAuthenticated.value).toBe(false);
    expect(loading.value).toBe(false);
  });

  it("traite aussi une erreur serveur comme « non connecté »", async () => {
    mockApi.fail("GET", "/api/auth/me", 500, "Boom");
    const { useAuth } = await load();
    const { fetchProfile, profile } = useAuth();
    await fetchProfile();
    expect(profile.value).toBeNull();
  });

  it("repasse à null un profil déjà chargé quand la session a expiré", async () => {
    const auth = await signIn();
    expect(auth.profile.value).not.toBeNull();
    mockApi.reset();
    mockApi.fail("GET", "/api/auth/me", 401, "Not authenticated");
    await auth.fetchProfile();
    expect(auth.profile.value).toBeNull();
  });

  it("passe loading à true pendant l'appel, puis à false", async () => {
    let release!: (value: unknown) => void;
    const gate = new Promise((resolve) => (release = resolve));
    mockApi.get("/api/auth/me", () => gate);
    const { useAuth } = await load();
    const { fetchProfile, loading } = useAuth();

    const pending = fetchProfile();
    expect(loading.value).toBe(true);
    release(RAW);
    await pending;

    expect(loading.value).toBe(false);
  });

  it("repasse loading à false même quand l'appel échoue", async () => {
    let fail!: (reason: unknown) => void;
    const gate = new Promise((_resolve, reject) => (fail = reject));
    mockApi.get("/api/auth/me", () => gate);
    const { useAuth } = await load();
    const { fetchProfile, loading } = useAuth();

    const pending = fetchProfile();
    expect(loading.value).toBe(true);
    fail(new Error("boom"));
    await pending;

    expect(loading.value).toBe(false);
  });
});

describe("useAuth : userName", () => {
  it.each([
    ["prénom et nom", { first_name: "Jean", last_name: "Dupont" }, "Jean Dupont"],
    ["prénom seul", { first_name: "Jean", last_name: "" }, "Jean"],
    ["nom seul", { first_name: "", last_name: "Dupont" }, "Dupont"],
    ["e-mail quand les deux sont vides", { first_name: "", last_name: "" }, "jean@x.fr"],
  ])("%s", async (_label, names, expected) => {
    const { userName } = await signIn({ ...RAW, ...names });
    expect(userName.value).toBe(expected);
  });
});

describe("useAuth : isAdmin", () => {
  it("est vrai pour un administrateur", async () => {
    const { isAdmin } = await signIn({ ...RAW, is_admin: true });
    expect(isAdmin.value).toBe(true);
  });

  it("est faux pour un utilisateur ordinaire", async () => {
    const { isAdmin } = await signIn({ ...RAW, is_admin: false });
    expect(isAdmin.value).toBe(false);
  });
});

describe("useAuth : refreshGroups", () => {
  it("met à jour les groupes sans toucher au reste du profil", async () => {
    const auth = await signIn();
    mockApi.reset();
    mockApi.get("/api/auth/me", { groups: ["g9"] });

    await auth.refreshGroups();

    expect(auth.profile.value).toMatchObject({ userId: "u1", email: "jean@x.fr", groups: ["g9"] });
  });

  it("donne [] quand le serveur n'envoie plus de groupes", async () => {
    const auth = await signIn();
    mockApi.reset();
    mockApi.get("/api/auth/me", {});
    await auth.refreshGroups();
    expect(auth.profile.value?.groups).toEqual([]);
  });

  it("ne bouge pas en cas d'échec", async () => {
    const auth = await signIn();
    mockApi.reset();
    mockApi.fail("GET", "/api/auth/me", 500, "Boom");
    await auth.refreshGroups();
    expect(auth.profile.value?.groups).toEqual(["g1", "g2"]);
  });

  it("ne crée pas de profil quand personne n'est connecté", async () => {
    mockApi.get("/api/auth/me", { groups: ["g9"] });
    const { useAuth } = await load();
    const { refreshGroups, profile } = useAuth();
    await refreshGroups();
    expect(profile.value).toBeNull();
  });
});

describe("useAuth : login", () => {
  it("redirige vers le backend en reprenant le paramètre redirect de l'URL", async () => {
    const location = { search: "?redirect=%2Fanalyses%2F3%3Fa%3D1", href: "" };
    vi.stubGlobal("location", location);
    const { useAuth } = await load();

    useAuth().login();

    expect(location.href).toBe(`${API_BASE}/api/auth/login?redirect=${encodeURIComponent("/analyses/3?a=1")}`);
  });

  it("revient sur /dashboard quand l'URL n'a pas de paramètre redirect", async () => {
    const location = { search: "", href: "" };
    vi.stubGlobal("location", location);
    const { useAuth } = await load();

    useAuth().login();

    expect(location.href).toBe(`${API_BASE}/api/auth/login?redirect=%2Fdashboard`);
  });
});

describe("useAuth : logout", () => {
  it("envoie un POST puis redirige vers l'URL de déconnexion renvoyée", async () => {
    const auth = await signIn();
    const location = { search: "", href: "" };
    vi.stubGlobal("location", location);
    mockApi.post("/api/auth/logout", { redirectUrl: "https://sso.example/logout" });

    await auth.logout();

    expect(mockApi.calls.at(-1)).toMatchObject({ method: "POST", path: "/api/auth/logout" });
    expect(location.href).toBe("https://sso.example/logout");
  });

  it("vide le profil local quand le serveur échoue", async () => {
    const auth = await signIn();
    mockApi.fail("POST", "/api/auth/logout", 500, "Boom");
    await auth.logout();
    expect(auth.profile.value).toBeNull();
    expect(auth.isAuthenticated.value).toBe(false);
  });
});