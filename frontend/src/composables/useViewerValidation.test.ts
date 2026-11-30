import { beforeEach, describe, expect, it, vi } from "vitest";

import { useViewerValidation } from "./useViewerValidation";

const apiFetch = vi.fn();
vi.mock("@/utils/api", () => ({
  apiFetch: (...args: unknown[]) => apiFetch(...args),
  userMessage: (e: Error) => e.message,
}));

const target = { predictionId: "p", elementId: "e", versionId: "v1", pageId: "page" };
const setup = () => useViewerValidation("d", () => "doc", () => "a");

describe("décisions depuis la liseuse", () => {
  beforeEach(() => {
    apiFetch.mockReset();
  });

  it("envoie la décision avec la version lue", async () => {
    apiFetch.mockResolvedValue({});
    expect(await setup().decide(target, "corrigé", "850")).toBe(true);
    const [url, options] = apiFetch.mock.calls[0];
    expect(url).toBe("/api/dossiers/d/documents/doc/pages/page/predictions/p/validations");
    expect(options.method).toBe("PUT");
    expect(JSON.parse(options.body)).toEqual({ status: "corrigé", corrected_value: "850", base_version_id: "v1" });
  });

  it("explique un refus et le dit à l'appelant, qui garde la saisie", async () => {
    apiFetch.mockRejectedValue(new Error("Ce résultat a changé"));
    const validation = setup();
    expect(await validation.decide(target, "validé")).toBe(false);
    expect(validation.error.value).toBe("Ce résultat a changé");
    expect(validation.busy.value).toBe(false);
  });
});
