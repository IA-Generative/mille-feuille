import { render, screen } from "@testing-library/vue";
import VueDsfr from "@gouvminint/vue-dsfr";
import { describe, expect, it } from "vitest";

import DraftFieldCard from "@/components/documents/DraftFieldCard.vue";
import type { DraftField } from "@/types/documentDraft";

const automatic = {
  name: "date",
  label: "Date",
  type: "date",
  required: true,
  instruction: "",
  source: { kind: "dossier_metadata", key: "generated_at" },
  current: { id: "v1", versionNumber: 1, value: null, status: "non_renseigné", origin: "analysis", sources: [] },
  sourceDetails: [],
  stale: false,
} as unknown as DraftField;

describe("DraftFieldCard", () => {
  it("ne présente pas comme manquant un champ rempli à la génération", () => {
    render(DraftFieldCard, {
      props: { field: automatic, attention: false, editable: true, generating: false },
      global: { plugins: [VueDsfr], stubs: { VIcon: true } },
    });

    expect(screen.getByText("Posé à la génération")).toBeTruthy();
    expect(screen.getByText("Écrit automatiquement quand le document est généré.")).toBeTruthy();
    expect(screen.queryByText("Non renseigné")).toBeNull();
  });
});
