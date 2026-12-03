import { beforeEach, describe, expect, it } from "vitest";

import { freezeTime } from "@/test/clock";
import { TIMEZONES, useTimezone } from "@/test/timezones";
import { EVENT_CATEGORIES, type DossierEvent } from "@/types/dossierEvent";

import { categoryOf, dayTitle, describeEvent } from "./dossierEvents";
import { formatDueDate } from "./due";

const event = (type: string, payload: Record<string, unknown> = {}): DossierEvent => ({
  id: "e1", type, actorId: null, actorName: null, createdAt: "2026-01-15T10:00:00Z", payload,
});
const lookups = { documentName: (id: string) => (id === "d1" ? "Contrat.pdf" : undefined) };
const d = (type: string, payload: Record<string, unknown> = {}) => describeEvent(event(type, payload), lookups);

describe("describeEvent", () => {
  it.each(EVENT_CATEGORIES.flatMap((c) => c.types))("« %s » : décrit, jamais le cas « inconnu », même sans aucun champ", (type) => {
    const { title, icon } = d(type);
    expect(title).not.toBe("");
    expect(icon).toMatch(/^ri-/);
    expect(icon).not.toBe("ri-history-line");
  });
  it("type inconnu : affiché tel quel, tirets bas remplacés", () => {
    expect(d("nouveau_type_a_venir")).toEqual({ icon: "ri-history-line", title: "nouveau type a venir" });
  });

  it.each([
    ["created", {}, "Dossier créé", undefined],
    ["created", { imported: true }, "Dossier créé", "Créé avant la mise en place de l'historique"],
    ["created", { assigned_to_creator: true }, "Dossier créé", "Confié à la personne qui l'a créé"],
    ["status_changed", { from: { name: "A" }, to: { name: "B" } }, "Statut modifié", "A → B"],
    ["status_changed", { to: { name: "B" } }, "Statut modifié", "Statut initial : B"],
    ["status_changed", { from: { name: "A" }, to: { name: "B" }, reason: "status_removed" }, "Statut modifié", "A → B · statut supprimé et remplacé"],
    ["status_changed", { from: { name: "A" }, to: { name: "B" }, reason: "inconnue" }, "Statut modifié", "A → B"],
    ["assignee_changed", { from: { name: "A" }, to: { name: "B" } }, "Réaffecté à B", "A → B"],
    ["assignee_changed", { to: { name: "B" } }, "Affecté à B", undefined],
    ["assignee_changed", { from: { name: "A" } }, "Affectation retirée", "Était affecté à A"],
    ["custom_value_changed", { field: { name: "Budget" }, from: null, to: true }, "« Budget » modifiée", "(vide) → Oui"],
    ["custom_value_changed", { from: false, to: 12 }, "« Colonne » modifiée", "Non → 12"],
    ["access_changed", { visibility: { to: "restricted" }, groups_added: ["/service-culture"] }, "Accès modifié", "Dossier restreint · Groupe « Service culture » ajouté"],
    ["access_changed", { visibility: { to: "autre" } }, "Accès modifié", "Visibilité modifiée"],
    ["admin_access", { write: true }, "Accès administrateur : modification", "En tant qu'administrateur, hors des groupes du dossier"],
    ["admin_access", {}, "Accès administrateur : consultation", "En tant qu'administrateur, hors des groupes du dossier"],
    ["closed", { status: { name: "Terminé" }, reason: "access_lost" }, "Dossier clôturé", "Terminé · la personne n'a plus accès au dossier"],
    ["analyse_assigned", { analyse_name: "Subvention" }, "Rattaché à l'analyse « Subvention »", undefined],
    ["analyse_assigned", {}, "Rattaché à une analyse", undefined],
    ["document_generated", { template_name: "Courrier", version_number: 2, incomplete: true }, "Document généré : Courrier", "Version 2 · incomplet"],
    ["document_downloaded", { format: "pdf" }, "Document téléchargé", "PDF"],
  ])("%s %j → « %s »", (type, payload, title, detail) => {
    const result = d(type, payload);
    expect(result.title).toBe(title);
    if (detail === undefined) expect(result.detail || undefined).toBeUndefined();
    else expect(result.detail).toBe(detail);
  });

  it("échéance : titre selon ce qui change, dates en français", () => {
    expect(d("due_date_changed", { to: "2026-02-01" })).toMatchObject({ title: "Échéance fixée", detail: formatDueDate("2026-02-01") });
    expect(d("due_date_changed", { from: "2026-02-01" })).toMatchObject({ title: "Échéance supprimée", detail: formatDueDate("2026-02-01") });
    expect(d("due_date_changed", { from: "2026-02-01", to: "2026-03-01" })).toMatchObject({
      title: "Échéance modifiée", detail: `${formatDueDate("2026-02-01")} → ${formatDueDate("2026-03-01")}`,
    });
  });

  describe("document ajouté", () => {
    it("nom retrouvé par identifiant, sinon titre sans nom", () => {
      expect(d("document_added", { document_id: "d1" }).title).toBe("Document ajouté : Contrat.pdf");
      expect(d("document_added", { document_id: "inconnu" }).title).toBe("Document ajouté");
    });
    it.each([[0, "1 Ko"], [1500, "2 Ko"], [999_999, "1000 Ko"], [2_500_000, "2.5 Mo"]])("taille %i → %s", (size, expected) => {
      expect(d("document_added", { mimetype: "application/pdf", size }).detail).toBe(`application/pdf · ${expected}`);
    });
    it("taille non numérique : ignorée", () => expect(d("document_added", { size: "12" }).detail).toBe(""));
  });

  // Défaut connu : sans nom de statut, le texte affiché contient littéralement « undefined ».
  it.fails("statut sans nom : n'affiche jamais « undefined »", () => {
    expect(d("status_changed").detail ?? "").not.toContain("undefined");
  });
});

describe("categoryOf", () => {
  it("catégorie d'un type connu, undefined pour un type inconnu", () => {
    expect(categoryOf("closed")?.value).toBe("status");
    expect(categoryOf("nouveau_type")).toBeUndefined();
  });
});

describe.each(TIMEZONES)("dayTitle, fuseau %s", (tz) => {
  beforeEach(() => {
    useTimezone(tz);
    freezeTime(new Date(2026, 0, 15, 10)); // jeudi 15 janvier 2026, heure locale
  });
  it("aujourd'hui, même tôt le matin ou tard le soir", () => {
    expect(dayTitle(new Date(2026, 0, 15, 0, 5).toISOString())).toBe("Aujourd'hui");
    expect(dayTitle(new Date(2026, 0, 15, 23, 55).toISOString())).toBe("Aujourd'hui");
  });
  it("hier", () => expect(dayTitle(new Date(2026, 0, 14, 23, 55).toISOString())).toBe("Hier"));
  it("avant-hier et jours futurs : date longue", () => {
    expect(dayTitle(new Date(2026, 0, 13, 12).toISOString())).toBe("mardi 13 janvier 2026");
    expect(dayTitle(new Date(2026, 0, 16, 12).toISOString())).toBe("vendredi 16 janvier 2026");
  });
});