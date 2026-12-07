import { describe, expect, it } from "vitest";

import { completeChat, parseJsonFromCompletion } from "@/composables/useLlmComplete";
import { mockApi } from "@/test/mockApi";

describe("completeChat", () => {
  it("envoie le prompt et le modèle, renvoie le texte produit", async () => {
    mockApi.post("/api/llm/complete", { content: "réponse simulée" });
    await expect(completeChat("Bonjour", "modele-test")).resolves.toBe("réponse simulée");
    expect(mockApi.calls).toEqual([
      { method: "POST", path: "/api/llm/complete", body: { prompt: "Bonjour", model: "modele-test" } },
    ]);
  });

  it("remonte l'erreur du serveur", async () => {
    mockApi.fail("POST", "/api/llm/complete", 503, "hub non configuré");
    await expect(completeChat("Bonjour", null)).rejects.toMatchObject({ status: 503 });
  });
});

describe("parseJsonFromCompletion", () => {
  it.each([
    ["un objet propre", '{"a": 1}', { a: 1 }],
    ["un tableau propre", '[{"name": "x"}]', [{ name: "x" }]],
    ["un bloc de code Markdown", '```json\n{"a": 1}\n```', { a: 1 }],
    ["un JSON entouré de texte", 'Voici la proposition : {"a": 1}. Bonne journée.', { a: 1 }],
  ])("lit %s", (_cas, content, expected) => {
    expect(parseJsonFromCompletion(content)).toEqual(expected);
  });

  it("rejette un JSON invalide", () => {
    expect(() => parseJsonFromCompletion("{a: 1,}")).toThrow(SyntaxError);
  });

  it.each([
    ["une réponse vide", ""],
    ["un texte sans JSON", "Je ne peux pas répondre."],
    ["un JSON tronqué", '{"a": 1'],
  ])("rejette %s avec un message clair", (_cas, content) => {
    expect(() => parseJsonFromCompletion(content)).toThrow("Réponse LLM invalide : JSON attendu.");
  });

  // Défaut connu : les crochets sont cherchés avant les accolades. Un objet qui contient un tableau
  // renvoie le tableau intérieur au lieu de l'objet.
  it.fails("renvoie l'objet entier quand il contient un tableau", () => {
    expect(parseJsonFromCompletion('{"tags": ["a"]}')).toEqual({ tags: ["a"] });
  });
});