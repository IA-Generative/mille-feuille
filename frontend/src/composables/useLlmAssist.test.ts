import { describe, expect, it } from "vitest";

import * as assist from "@/composables/useLlmAssist";
import { mockApi } from "@/test/mockApi";

/** Simule la réponse du LLM : aucun appel réel. */
const reply = (content: string) => mockApi.post("/api/llm/complete", { content });
const sent = () => mockApi.calls[0].body as { prompt: string; model: string | null };

describe("hasEnoughWords", () => {
  it.each([
    ["", false],
    ["   ", false],
    ["un deux", false],
    ["un deux trois", true],
    ["un deux trois quatre", true],
    ["  un    deux  ", false],
    ["  un \n\t deux    trois  ", true],
    ["...", false],
    ["?!", false],
  ])("%j → %s", (text, expected) => {
    expect(assist.hasEnoughWords(text)).toBe(expected);
  });

  // Défaut connu : des signes séparés par des espaces comptent comme des mots.
  it.fails("ne compte pas la ponctuation seule comme des mots", () => {
    expect(assist.hasEnoughWords("! ? .")).toBe(false);
  });

  it("annonce le même seuil dans l'aide affichée", () => {
    expect(assist.MIN_ASSIST_WORDS).toBe(3);
    expect(assist.ASSIST_MIN_WORDS_HINT).toContain("au moins 3 mots");
  });
});

describe("prompts avec brouillon", () => {
  const field = { templateName: "Courrier", label: "Échéance", name: "echeance", type: "date", source: "vient du dossier" };

  it.each([
    ["classification", (d: string) => assist.suggestClassificationPrompt(d), "classifier des documents"],
    ["extraction", (d: string) => assist.suggestExtractionPrompt(d), "extraire des entités"],
    ["agent", (d: string) => assist.suggestAgentPrompt(d), "agent d'analyse de dossier"],
    ["description d'analyse", (d: string) => assist.suggestAnalyseDescription(d), "description structurée"],
    ["description de modèle", (d: string) => assist.suggestTemplateDescription(d, { name: "Courrier" }), "« Courrier »"],
    ["consignes de modèle", (d: string) => assist.suggestTemplateInstructions(d, { name: "Courrier", description: "" }), "consignes générales"],
    ["consigne de champ", (d: string) => assist.suggestFieldInstruction(d, field), "« Échéance » (nom echeance, type date)"],
  ])("%s : reprend le brouillon nettoyé, seulement s'il existe", async (_cas, suggest, expected) => {
    reply("texte");
    await expect(suggest("  contrôler les pièces  ")).resolves.toBe("texte");
    expect(sent().prompt).toContain(expected);
    expect(sent().prompt).toContain('"contrôler les pièces"');

    mockApi.reset();
    reply("texte");
    await suggest("   ");
    expect(sent().prompt).toContain(expected);
    expect(sent().prompt).not.toContain("L'utilisateur");
  });

  it("transmet le modèle choisi, null par défaut (« Auto »)", async () => {
    reply("texte");
    await assist.suggestAgentPrompt("", "modele-test");
    expect(sent().model).toBe("modele-test");

    mockApi.reset();
    reply("texte");
    await assist.suggestAgentPrompt();
    expect(sent().model).toBeNull();
  });

  it("utilise des valeurs de repli quand le contexte est vide", async () => {
    reply("texte");
    await assist.suggestTemplateDescription("", { name: "" });
    expect(sent().prompt).toContain("« sans nom »");

    mockApi.reset();
    reply("texte");
    await assist.suggestTemplateInstructions("", { name: "", description: " Réponse à un recours " });
    expect(sent().prompt).toContain("« sans nom » (Réponse à un recours)");

    mockApi.reset();
    reply("texte");
    await assist.suggestFieldInstruction("", { ...field, templateName: "", label: "" });
    expect(sent().prompt).toContain("« echeance »");
    expect(sent().prompt).toContain("« sans nom »");
  });
});

describe("suggestions JSON", () => {
  it.each([
    ["suggestLabels", () => assist.suggestLabels(), [{ name: "Facture", definition: "Une facture" }]],
    ["suggestEntities", () => assist.suggestEntities(), [{ name: "montant", definition: "d", type: "nombre", nature: "entité" }]],
    ["suggestEntityDefinition", () => assist.suggestEntityDefinition("montant"), { definition: "d", type: "nombre", nature: "entité" }],
  ])("%s lit le JSON de la réponse", async (_nom, suggest, expected) => {
    reply("```json\n" + JSON.stringify(expected) + "\n```");
    await expect(suggest()).resolves.toEqual(expected);
    expect(sent().prompt).toContain("JSON strict");
  });

  it("suggestLabelDefinition cite le nom du label", async () => {
    reply("Une facture.");
    await expect(assist.suggestLabelDefinition("Facture")).resolves.toBe("Une facture.");
    expect(sent().prompt).toContain('"Facture"');
  });

  it("rejette une réponse qui n'est pas du JSON", async () => {
    reply("désolé");
    await expect(assist.suggestLabels()).rejects.toThrow("JSON attendu");
  });
});