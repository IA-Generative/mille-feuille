import { beforeEach, describe, expect, it, vi } from "vitest";

import { mockApi } from "@/test/mockApi";
import { freshImport } from "@/test/singletons";

const BASE = "/api/analyses/a1/classification/labels/l1/examples";
const image = { id: "e1", name: "modele.png", kind: "image", size: 2048 };

// Module neuf à chaque test : `examplesByLabel` est une variable de module.
const load = () => freshImport(() => import("@/composables/useLabelExamples"));

const fetchMock = vi.fn();
const createObjectURL = vi.fn();
const revokeObjectURL = vi.fn();

// Les aperçus passent par fetch() (pas apiFetch) : on le simule aussi. jsdom n'a pas createObjectURL.
beforeEach(() => {
  fetchMock.mockReset().mockResolvedValue({ ok: true, blob: async () => new Blob() });
  createObjectURL.mockReset().mockReturnValue("blob:apercu");
  revokeObjectURL.mockReset();
  vi.stubGlobal("fetch", fetchMock);
  vi.stubGlobal("URL", Object.assign(class extends URL {}, { createObjectURL, revokeObjectURL }));
});

const file = (name: string, type = "image/png", size = 10) => {
  const f = new File(["x"], name, { type });
  Object.defineProperty(f, "size", { value: size });
  return f;
};

describe("formatSize", () => {
  it.each([
    [0, "1 Ko"],
    [2048, "2 Ko"],
    [1024 * 1024, "1,0 Mo"],
    [1.5 * 1024 * 1024, "1,5 Mo"],
  ])("%i octets → %s", async (bytes, expected) => {
    const { formatSize } = await load();
    expect(formatSize(bytes)).toBe(expected);
  });
});

describe("chargement (seedExamples)", () => {
  it("convertit les exemples et charge leurs aperçus", async () => {
    const { seedExamples, useLabelExamples, examplesExist } = await load();
    seedExamples("a1", [{ id: "l1", examples: [{ ...image, page_count: 2 }] }]);
    const { listOf, countOf, examplesOf } = useLabelExamples();

    await vi.waitFor(() => expect(listOf("l1")[0].previewUrl).toBe("blob:apercu"));
    expect(listOf("l1")[0]).toMatchObject({ pageCount: 2, fileUrl: `${BASE}/e1/file`, pagePreviews: ["blob:apercu", "blob:apercu"] });
    expect(fetchMock.mock.calls[1][0]).toContain(`${BASE}/e1/pages/2`);
    expect(countOf("l1")).toBe(1);
    expect(examplesOf("l1").value).toHaveLength(1);
    expect(examplesExist("e1")).toBe(true);
  });

  it("champs absents : page_count déduit du type, label sans exemples", async () => {
    const { seedExamples, useLabelExamples, examplesExist } = await load();
    seedExamples("a1", [{ id: "l1", examples: [image, { ...image, id: "e2", kind: "pdf" }] }, { id: "l2" }]);
    const { listOf, countOf, examplesOf } = useLabelExamples();

    expect(listOf("l1").map((e) => e.pageCount)).toEqual([1, 0]);
    expect(listOf("l2")).toEqual([]);
    expect(countOf("inconnu")).toBe(0);
    expect(listOf("inconnu")).toEqual([]);
    expect(examplesOf("inconnu").value).toEqual([]);
    expect(examplesExist("inconnu")).toBe(false);
  });

  it.each([
    ["réponse 404", () => fetchMock.mockResolvedValue({ ok: false })],
    ["réseau coupé", () => fetchMock.mockRejectedValue(new TypeError("coupé"))],
  ])("aperçu en échec (%s) : l'exemple reste utilisable", async (_cas, breakFetch) => {
    breakFetch();
    const { seedExamples, useLabelExamples } = await load();
    seedExamples("a1", [{ id: "l1", examples: [image] }]);
    const { listOf } = useLabelExamples();
    await vi.waitFor(() => expect(listOf("l1")[0].pagePreviews).toEqual([null]));
    expect(listOf("l1")[0].previewUrl).toBeNull();
  });

  it("ne retélécharge pas un aperçu déjà chargé", async () => {
    const { seedExamples, useLabelExamples } = await load();
    const labels = [{ id: "l1", examples: [image] }];
    seedExamples("a1", labels);
    await vi.waitFor(() => expect(useLabelExamples().listOf("l1")[0].previewUrl).toBe("blob:apercu"));
    seedExamples("a1", labels);
    expect(fetchMock).toHaveBeenCalledTimes(1);
  });

  it("libère les URL d'un exemple disparu pendant le chargement", async () => {
    const { seedExamples } = await load();
    seedExamples("a1", [{ id: "l1", examples: [image] }]);
    seedExamples("a1", [{ id: "l1", examples: [] }]);
    await vi.waitFor(() => expect(revokeObjectURL).toHaveBeenCalledWith("blob:apercu"));
  });
});

describe("addFiles", () => {
  it("envoie les fichiers et ajoute les exemples créés", async () => {
    mockApi.post(BASE, [image]);
    const { useLabelExamples } = await load();
    const { addFiles, countOf } = useLabelExamples();
    await expect(addFiles("a1", "l1", [file("modele.png")])).resolves.toEqual([]);
    expect(countOf("l1")).toBe(1);
    expect((mockApi.calls[0].body as FormData).getAll("files")).toHaveLength(1);
  });

  it.each([
    ["format refusé", [file("a.txt", "text/plain")], "format non pris en charge"],
    ["fichier trop lourd", [file("b.png", "image/png", 11 * 1024 * 1024)], "plus de 10,0 Mo"],
    ["trop de fichiers", Array.from({ length: 11 }, (_, i) => file(`${i}.png`)), "10 exemples maximum"],
  ])("%s : message, aucun envoi", async (_cas, files, message) => {
    const { useLabelExamples } = await load();
    const errors = await useLabelExamples().addFiles("a1", "l1", files);
    expect(errors.join(" ")).toContain(message);
    expect(mockApi.calls).toEqual([]);
  });

  it("renvoie le message du serveur en cas d'erreur", async () => {
    mockApi.fail("POST", BASE, 422, "Fichier illisible");
    const { useLabelExamples } = await load();
    const { addFiles, countOf } = useLabelExamples();
    await expect(addFiles("a1", "l1", [file("a.png")])).resolves.toEqual(["Fichier illisible"]);
    expect(countOf("l1")).toBe(0);
  });
});

describe("removeExample", () => {
  async function seeded() {
    const mod = await load();
    mod.seedExamples("a1", [{ id: "l1", examples: [image] }]);
    const api = mod.useLabelExamples();
    await vi.waitFor(() => expect(api.listOf("l1")[0].previewUrl).toBe("blob:apercu"));
    return api;
  }

  it("retire l'exemple et libère son aperçu", async () => {
    mockApi.on("DELETE", `${BASE}/e1`);
    const { removeExample, countOf } = await seeded();
    await expect(removeExample("a1", "l1", "e1")).resolves.toBeNull();
    expect(countOf("l1")).toBe(0);
    expect(revokeObjectURL).toHaveBeenCalledWith("blob:apercu");
  });

  it("404 : déjà supprimé côté serveur, on le retire quand même", async () => {
    mockApi.fail("DELETE", `${BASE}/e1`, 404);
    const { removeExample, countOf } = await seeded();
    await expect(removeExample("a1", "l1", "e1")).resolves.toBeNull();
    expect(countOf("l1")).toBe(0);
  });

  it("autre erreur : garde l'exemple et renvoie un message", async () => {
    mockApi.fail("DELETE", `${BASE}/e1`, 500, "Suppression impossible");
    const { removeExample, countOf } = await seeded();
    await expect(removeExample("a1", "l1", "e1")).resolves.toBe("Suppression impossible");
    expect(countOf("l1")).toBe(1);
  });
});