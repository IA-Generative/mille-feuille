import { beforeEach, describe, expect, it, vi } from "vitest";

// vitest.setup.ts remplace apiFetch par un faux dans tous les tests : on charge le vrai module,
// et on prend apiFetch, ApiError et userMessage du MÊME objet (sinon instanceof échoue).
type Api = typeof import("@/utils/api");
let api: Api;
beforeEach(async () => {
  api = await vi.importActual<Api>("@/utils/api");
});

/** Simule fetch (jamais le réseau) : une Response fixe, et renvoie le mock pour inspecter l'appel. */
function reply(body: BodyInit | null, init: ResponseInit = {}) {
  const fetchMock = vi.fn().mockResolvedValue(new Response(body, init));
  vi.stubGlobal("fetch", fetchMock);
  return fetchMock;
}
const json = (value: unknown, init: ResponseInit = {}) => reply(JSON.stringify(value), init);

/** Appelle apiFetch en attendant une erreur, et la renvoie typée. */
async function failure(path = "/x") {
  const error = await api.apiFetch(path).catch((e: unknown) => e);
  expect(error).toBeInstanceOf(api.ApiError);
  return error as InstanceType<Api["ApiError"]>;
}

describe("apiFetch : succès", () => {
  it("renvoie le corps JSON", async () => {
    json({ a: 1 }, { status: 200 });
    await expect(api.apiFetch("/x")).resolves.toEqual({ a: 1 });
  });

  it("renvoie undefined pour un 204 sans corps", async () => {
    reply(null, { status: 204 });
    await expect(api.apiFetch("/x")).resolves.toBeUndefined();
  });

  it("rejette si un succès n'a pas un corps JSON valide", async () => {
    reply("<html>", { status: 200 });
    await expect(api.apiFetch("/x")).rejects.toBeInstanceOf(SyntaxError);
  });
});

describe("apiFetch : erreurs HTTP", () => {
  it.each([400, 401, 403, 404, 422, 500, 503])("un %i lève un ApiError portant le statut", async (status) => {
    json({ detail: "Oups" }, { status });
    expect((await failure()).status).toBe(status);
  });

  it("utilise un detail texte comme message", async () => {
    json({ detail: "Analyse introuvable" }, { status: 404, statusText: "Not Found" });
    const error = await failure();
    expect(error.message).toBe("Analyse introuvable");
    expect(error.detail).toBe("Analyse introuvable");
  });

  it("utilise le message d'un detail structuré et garde l'objet complet", async () => {
    const detail = { code: "too_long", message: "Texte trop long" };
    json({ detail }, { status: 422 });
    const error = await failure();
    expect(error.message).toBe("Texte trop long");
    expect(error.detail).toEqual(detail);
  });

  it("prend le premier message d'une liste de validation FastAPI, sans « Value error, »", async () => {
    const detail = [
      { loc: ["body", "name"], msg: "Value error, Nom invalide", type: "value_error" },
      { loc: ["body", "age"], msg: "autre", type: "x" },
    ];
    json({ detail }, { status: 422 });
    const error = await failure();
    expect(error.message).toBe("Nom invalide");
    expect(error.detail).toEqual(detail);
  });

  it("retombe sur le libellé HTTP quand il n'y a pas de detail exploitable", async () => {
    json({ detail: { code: "x" } }, { status: 409, statusText: "Conflict" });
    expect((await failure()).message).toBe("Conflict");
  });

  it("retombe sur le libellé HTTP quand le corps d'erreur n'est pas du JSON", async () => {
    reply("<html>Bad gateway</html>", { status: 502, statusText: "Bad Gateway" });
    const error = await failure();
    expect(error.message).toBe("Bad Gateway");
    expect(error.detail).toBeUndefined();
  });

  it("donne un message vide quand statusText est vide (HTTP/2)", async () => {
    reply(null, { status: 500 });
    expect((await failure()).message).toBe("");
  });

  it("laisse passer l'erreur réseau telle quelle", async () => {
    const networkError = new TypeError("Failed to fetch");
    vi.stubGlobal("fetch", vi.fn().mockRejectedValue(networkError));
    await expect(api.apiFetch("/x")).rejects.toBe(networkError);
  });
});

describe("apiFetch : requête envoyée", () => {
  it("préfixe le chemin par API_BASE_URL, envoie les cookies et un Content-Type JSON", async () => {
    const fetchMock = json({}, { status: 200 });
    await api.apiFetch("/api/ping");
    const [url, init] = fetchMock.mock.calls[0];
    expect(url).toBe(`${api.API_BASE_URL}/api/ping`);
    expect(init.credentials).toBe("include");
    expect(init.headers).toEqual({ "Content-Type": "application/json" });
  });

  it("transmet méthode et corps, et ajoute les en-têtes de l'appelant", async () => {
    const fetchMock = json({}, { status: 200 });
    await api.apiFetch("/x", { method: "POST", body: '{"a":1}', headers: { "X-Test": "1" } });
    const init = fetchMock.mock.calls[0][1];
    expect(init.method).toBe("POST");
    expect(init.body).toBe('{"a":1}');
    expect(init.headers).toEqual({ "Content-Type": "application/json", "X-Test": "1" });
  });

  it("laisse l'appelant écraser le Content-Type", async () => {
    const fetchMock = json({}, { status: 200 });
    await api.apiFetch("/x", { headers: { "Content-Type": "text/plain" } });
    expect(fetchMock.mock.calls[0][1].headers).toEqual({ "Content-Type": "text/plain" });
  });

  it("n'impose aucun Content-Type pour un FormData (le navigateur pose le boundary)", async () => {
    const fetchMock = json({}, { status: 200 });
    await api.apiFetch("/x", { method: "POST", body: new FormData() });
    expect(fetchMock.mock.calls[0][1].headers).toBeUndefined();
  });
});

describe("userMessage", () => {
  const FALLBACK = "L'analyse n'a pas pu être chargée.";

  it("garde un vrai message du backend", () => {
    expect(api.userMessage(new api.ApiError(404, "Analyse introuvable"), FALLBACK)).toBe("Analyse introuvable");
  });

  it.each([
    [401, "", "Votre session a expiré. Reconnectez-vous pour continuer."],
    [401, "Not authenticated", "Votre session a expiré. Reconnectez-vous pour continuer."],
    [403, "Forbidden", "Vous n'avez pas les droits pour afficher cette section."],
    [404, "Not Found", "Cette section est introuvable. Elle a peut-être été supprimée, ou vous n'y avez pas accès."],
    [404, "not found", "Cette section est introuvable. Elle a peut-être été supprimée, ou vous n'y avez pas accès."],
  ])("traduit un message générique (%i « %s »)", (status, message, expected) => {
    expect(api.userMessage(new api.ApiError(status, message), FALLBACK)).toBe(expected);
  });

  it("ajoute une consigne au texte de repli pour les autres statuts", () => {
    expect(api.userMessage(new api.ApiError(500, "Internal Server Error"), FALLBACK)).toBe(
      `${FALLBACK} Réessayez dans un instant ; si le problème continue, contactez l'équipe.`,
    );
  });

  it("explique une coupure réseau (TypeError de fetch)", () => {
    expect(api.userMessage(new TypeError("Failed to fetch"), FALLBACK)).toBe(
      "Impossible de joindre le serveur. Vérifiez votre connexion puis réessayez.",
    );
  });

  it.each([new Error("boom"), "texte", null, undefined])("renvoie le texte de repli pour %s", (error) => {
    expect(api.userMessage(error, FALLBACK)).toBe(FALLBACK);
  });
});