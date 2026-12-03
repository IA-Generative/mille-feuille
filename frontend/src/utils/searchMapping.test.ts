import { describe, expect, it } from "vitest";

import type { SearchSettings } from "@/types/search";

import {
  fromSettings,
  toAnalyseSearch,
  toDossierIndex,
  toImpact,
  toOverview,
  toRebuild,
  toSettings,
  type AnalyseSearchOut,
  type DossierIndexOut,
  type ImpactOut,
  type OverviewOut,
  type RebuildOut,
  type SearchSettingsOut,
} from "./searchMapping";

const settingsOut: SearchSettingsOut = {
  strategy: "classique", chunk_model: "modele-decoupage", size: 800, overlap: 100, window: 2, embedding_model: "modele-embeddings",
};
const settings: SearchSettings = {
  strategy: "classique", chunkModel: "modele-decoupage", size: 800, overlap: 100, window: 2, embeddingModel: "modele-embeddings",
};
const overviewOut: OverviewOut = {
  dossiers: 10, indexed: 8, current: 6, obsolete: 2, errors: 1, rebuilding: 1, queued: 3, to_validate: 4,
};
const rebuildOut: RebuildOut = { id: "r1", status: "building", total_pages: 120, done_pages: 45, error: null };

describe("toSettings", () => {
  it("snake_case → camelCase", () => {
    expect(toSettings(settingsOut)).toEqual(settings);
  });
  it("modèles nuls : conservés à null", () => {
    expect(toSettings({ ...settingsOut, chunk_model: null, embedding_model: null })).toMatchObject({ chunkModel: null, embeddingModel: null });
  });
  it("valeurs à zéro : conservées (chevauchement et fenêtre nuls)", () => {
    expect(toSettings({ ...settingsOut, overlap: 0, window: 0 })).toMatchObject({ overlap: 0, window: 0 });
  });
});

describe("fromSettings", () => {
  it("camelCase → snake_case", () => {
    expect(fromSettings(settings)).toEqual(settingsOut);
  });
  it("modèle vide : envoyé comme null (« celui de la plateforme »)", () => {
    expect(fromSettings({ ...settings, chunkModel: "", embeddingModel: "" })).toMatchObject({ chunk_model: null, embedding_model: null });
  });
  it("modèle nul : reste null", () => {
    expect(fromSettings({ ...settings, chunkModel: null, embeddingModel: null })).toMatchObject({ chunk_model: null, embedding_model: null });
  });
  it("aller-retour : fromSettings(toSettings(x)) redonne x quand les modèles sont renseignés", () => {
    expect(fromSettings(toSettings(settingsOut))).toEqual(settingsOut);
  });
  it("aller-retour : un modèle absent reste absent", () => {
    const sansModeles = { ...settingsOut, chunk_model: null, embedding_model: null };
    expect(fromSettings(toSettings(sansModeles))).toEqual(sansModeles);
  });
});

describe("toOverview", () => {
  it("snake_case → camelCase (to_validate → toValidate)", () => {
    expect(toOverview(overviewOut)).toEqual({
      dossiers: 10, indexed: 8, current: 6, obsolete: 2, errors: 1, rebuilding: 1, queued: 3, toValidate: 4,
    });
  });
  it("tous les compteurs à zéro : conservés", () => {
    const zeros: OverviewOut = { dossiers: 0, indexed: 0, current: 0, obsolete: 0, errors: 0, rebuilding: 0, queued: 0, to_validate: 0 };
    expect(Object.values(toOverview(zeros))).toEqual([0, 0, 0, 0, 0, 0, 0, 0]);
  });
});

describe("toAnalyseSearch", () => {
  const out: AnalyseSearchOut = {
    settings: settingsOut,
    problem: "Aucun modèle d'embeddings",
    overview: overviewOut,
    versions: [
      { id: "v2", created_at: "2026-02-01T09:00:00Z", content: settingsOut },
      { id: "v1", created_at: "2026-01-01T09:00:00Z", content: { ...settingsOut, size: 500 } },
    ],
  };

  it("convertit les réglages, l'aperçu et chaque version", () => {
    expect(toAnalyseSearch(out)).toEqual({
      settings,
      problem: "Aucun modèle d'embeddings",
      overview: toOverview(overviewOut),
      versions: [
        { id: "v2", createdAt: "2026-02-01T09:00:00Z", content: settings },
        { id: "v1", createdAt: "2026-01-01T09:00:00Z", content: { ...settings, size: 500 } },
      ],
    });
  });
  it("l'ordre des versions est conservé", () => {
    expect(toAnalyseSearch(out).versions.map((v) => v.id)).toEqual(["v2", "v1"]);
  });
  it("aperçu nul : reste null", () => {
    expect(toAnalyseSearch({ ...out, overview: null }).overview).toBeNull();
  });
  it("aucune version : tableau vide", () => {
    expect(toAnalyseSearch({ ...out, versions: [] }).versions).toEqual([]);
  });
  it("aucun problème : null conservé", () => {
    expect(toAnalyseSearch({ ...out, problem: null }).problem).toBeNull();
  });
});

describe("toImpact", () => {
  const out: ImpactOut = { problem: null, changes_index: true, obsolete_dossiers: 3, indexed_dossiers: 9, uses_ai_chunking: false };

  it("snake_case → camelCase", () => {
    expect(toImpact(out)).toEqual({ problem: null, changesIndex: true, obsoleteDossiers: 3, indexedDossiers: 9, usesAiChunking: false });
  });
  it("les faux ne sont pas écrasés par une valeur par défaut", () => {
    expect(toImpact({ ...out, changes_index: false, uses_ai_chunking: false })).toMatchObject({ changesIndex: false, usesAiChunking: false });
  });
  it("problème renseigné : texte conservé tel quel", () => {
    expect(toImpact({ ...out, problem: "Modèle <inconnu> « x »" }).problem).toBe("Modèle <inconnu> « x »");
  });
});

describe("toRebuild", () => {
  it("snake_case → camelCase", () => {
    expect(toRebuild(rebuildOut)).toEqual({ id: "r1", status: "building", totalPages: 120, donePages: 45, error: null });
  });
  it.each(["queued", "building", "swapped", "finalized", "rolled_back", "failed"] as const)("le statut « %s » passe tel quel", (status) => {
    expect(toRebuild({ ...rebuildOut, status }).status).toBe(status);
  });
  it("erreur renseignée : conservée", () => {
    expect(toRebuild({ ...rebuildOut, status: "failed", error: "Délai dépassé" }).error).toBe("Délai dépassé");
  });
  it("aucune page : zéros conservés", () => {
    expect(toRebuild({ ...rebuildOut, total_pages: 0, done_pages: 0 })).toMatchObject({ totalPages: 0, donePages: 0 });
  });
});

describe("toDossierIndex", () => {
  const out: DossierIndexOut = {
    freshness: "current", status: "ready", chunk_count: 42, error: null, problem: null, rebuild: rebuildOut,
  };

  it("snake_case → camelCase, reconstruction comprise", () => {
    expect(toDossierIndex(out)).toEqual({
      freshness: "current", status: "ready", chunkCount: 42, error: null, problem: null, rebuild: toRebuild(rebuildOut),
    });
  });
  it("aucune reconstruction : null", () => {
    expect(toDossierIndex({ ...out, rebuild: null }).rebuild).toBeNull();
  });
  it("dossier jamais indexé : fraîcheur « none », statut nul, aucun passage", () => {
    expect(toDossierIndex({ ...out, freshness: "none", status: null, chunk_count: 0, rebuild: null })).toMatchObject({
      freshness: "none", status: null, chunkCount: 0, rebuild: null,
    });
  });
  it("erreur et problème : conservés", () => {
    expect(toDossierIndex({ ...out, status: "error", error: "Échec", problem: "Pas de modèle" })).toMatchObject({
      status: "error", error: "Échec", problem: "Pas de modèle",
    });
  });
});
