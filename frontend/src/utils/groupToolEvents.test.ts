import { describe, expect, it } from "vitest";

import type { StreamEvent } from "@/composables/useChatStream";

import { groupToolEvents } from "./groupToolEvents";

const ev = (kind: string, data: Record<string, unknown> = {}): StreamEvent => ({ kind, data });

describe("groupToolEvents", () => {
  it("aucun événement : aucune étape", () => expect(groupToolEvents([])).toEqual([]));
  it("un appel puis son résultat : une étape terminée, arguments et aperçu conservés", () => {
    expect(groupToolEvents([ev("tool_call", { tool_name: "search", arguments: { q: "loi" } }), ev("tool_result", { preview: "3 résultats" })]))
      .toEqual([{ name: "search", args: { q: "loi" }, result: "3 résultats", status: "done" }]);
  });
  it("un appel sans résultat : étape en cours", () => {
    expect(groupToolEvents([ev("tool_call", { tool_name: "A" })])).toEqual([{ name: "A", args: {}, result: null, status: "running" }]);
  });
  it("champs absents : nom « outil », arguments {}, aperçu vide ; un aperçu non texte est converti", () => {
    expect(groupToolEvents([ev("tool_call"), ev("tool_result")])[0]).toEqual({ name: "outil", args: {}, result: "", status: "done" });
    expect(groupToolEvents([ev("tool_call", { tool_name: "A" }), ev("tool_result", { preview: 42 })])[0].result).toBe("42");
  });
  it("l'ordre des appels est conservé, un même outil appelé deux fois donne deux étapes", () => {
    const steps = groupToolEvents([ev("tool_call", { tool_name: "A" }), ev("tool_result"), ev("tool_call", { tool_name: "A" }), ev("tool_result")]);
    expect(steps.map((s) => [s.name, s.status])).toEqual([["A", "done"], ["A", "done"]]);
  });
  it("deux appels ouverts : un résultat ferme le plus récent", () => {
    const steps = groupToolEvents([ev("tool_call", { tool_name: "A" }), ev("tool_call", { tool_name: "B" }), ev("tool_result", { preview: "r" })]);
    expect(steps.map((s) => [s.name, s.status])).toEqual([["A", "running"], ["B", "done"]]);
  });
  it("une erreur ferme l'étape en cours, sans résultat", () => {
    expect(groupToolEvents([ev("tool_call", { tool_name: "A" }), ev("error")])).toEqual([{ name: "A", args: {}, result: null, status: "error" }]);
  });
  it("résultat ou erreur sans appel ouvert, événement inconnu : ignorés", () => {
    expect(groupToolEvents([ev("tool_result", { preview: "x" }), ev("error"), ev("delta"), ev("inconnu")])).toEqual([]);
  });
});