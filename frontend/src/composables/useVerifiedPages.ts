import { ref } from "vue";

import { apiFetch, userMessage } from "@/utils/api";

// Les pages « vérifiées en entier » : tout ce qu'il fallait y trouver a été vu par une personne. C'est ce qui permet de
// mesurer ce que le modèle manque. Une vérification ne vaut que pour les classes et entités qu'il y avait alors : une
// page est « à revérifier » quand il en a été ajouté ou modifié depuis.

export interface MissingDefinition {
  kind: "label" | "entity";
  name: string;
  reason: "added" | "changed";
}

export interface StalePage {
  /** Faux : marquée avant que l'on enregistre ce qu'une vérification couvre. */
  known: boolean;
  toReview: MissingDefinition[];
}

interface VerifiedRow {
  page_id: string;
  complete: boolean;
  covered: object | null;
  to_review: MissingDefinition[];
}

export function useVerifiedPages(dossierId: string) {
  /** Pages vérifiées pour toutes les classes et entités en cours. */
  const verified = ref(new Set<string>());
  /** Pages vérifiées, mais pas pour tout ce qu'il y a à chercher aujourd'hui. */
  const stale = ref(new Map<string, StalePage>());
  const busy = ref(false);
  const error = ref("");

  async function load() {
    try {
      const data = await apiFetch<VerifiedRow[]>(`/api/dossiers/${dossierId}/verified-pages`);
      verified.value = new Set(data.filter((row) => row.complete).map((row) => row.page_id));
      stale.value = new Map(
        data
          .filter((row) => !row.complete)
          .map((row) => [row.page_id, { known: !!row.covered, toReview: row.to_review }]),
      );
    } catch {
      verified.value = new Set();
      stale.value = new Map();
    }
  }

  async function set(pageIds: string[], value: boolean) {
    busy.value = true;
    error.value = "";
    try {
      for (const pageId of pageIds) {
        await apiFetch(`/api/dossiers/${dossierId}/pages/${pageId}/verification`, {
          method: "PUT",
          body: JSON.stringify({ verified: value }),
        });
      }
    } catch (e) {
      error.value = userMessage(e, "La page n'a pas pu être marquée.");
    } finally {
      // Relu aussi après un échec au milieu d'un document : on montre ce qui est vraiment enregistré.
      await load();
      busy.value = false;
    }
  }

  return { verified, stale, busy, error, load, set };
}
