import { ref } from "vue";

import { apiFetch, userMessage } from "@/utils/api";

// Décider d'un résultat depuis la liseuse : valider, corriger, rejeter, consulter l'historique et restaurer. La
// décision porte sur la version lue : si quelqu'un a décidé entre-temps, le serveur refuse (409) sans rien écraser.

export interface Decidable {
  predictionId?: string;
  elementId: string;
  versionId?: string;
  pageId: string;
}

export interface ResultVersion {
  id: string;
  value: string;
  author: string;
  decision: string;
  /** La version porte une zone redessinée. */
  zone: boolean;
  createdAt: string;
}

export interface Rect {
  xMin: number;
  yMin: number;
  xMax: number;
  yMax: number;
}

const text = (value: any) => String(value?.value ?? value?.label ?? "");

export function useViewerValidation(dossierId: string, documentId: () => string, analysisId: () => string | undefined) {
  const busy = ref(false);
  const error = ref("");
  const elementUrl = (elementId: string) => `/api/dossiers/${dossierId}/analyses-dossier/${analysisId()}/elements/${elementId}`;

  async function run(action: () => Promise<unknown>): Promise<boolean> {
    busy.value = true;
    error.value = "";
    try {
      await action();
      return true;
    } catch (e) {
      error.value = userMessage(e, "La décision n'a pas pu être enregistrée.");
      return false;
    } finally {
      busy.value = false;
    }
  }

  const decide = (target: Decidable, status: "validé" | "corrigé" | "rejeté", correctedValue?: string, zone?: Rect) =>
    run(() =>
      apiFetch(
        `/api/dossiers/${dossierId}/documents/${documentId()}/pages/${target.pageId}/predictions/${target.predictionId}/validations`,
        {
          method: "PUT",
          body: JSON.stringify({
            status,
            corrected_value: correctedValue,
            base_version_id: target.versionId,
            bounding_box: zone && { x_min: zone.xMin, y_min: zone.yMin, x_max: zone.xMax, y_max: zone.yMax },
          }),
        },
      ),
    );

  /** Prend le verrou avant une correction ; refusé si quelqu'un d'autre l'a. */
  const lock = (elementId: string) => run(() => apiFetch(`${elementUrl(elementId)}/lock`, { method: "POST" }));
  const unlock = (elementId: string) =>
    apiFetch(`${elementUrl(elementId)}/lock`, { method: "DELETE" }).catch(() => undefined);

  const versions = async (elementId: string): Promise<ResultVersion[]> => {
    const data = await apiFetch<any[]>(`${elementUrl(elementId)}/versions`);
    return data.map((v) => ({
      id: v.id,
      value: text(v.value),
      author: v.origin === "instructor" ? (v.author_id ?? "une personne") : "le modèle",
      decision: v.validation_status ?? (v.restored_from_version_id ? "restaurée" : ""),
      zone: !!v.bounding_box_id,
      createdAt: v.created_at,
    }));
  };

  const restore = (elementId: string, versionId: string) =>
    run(() => apiFetch(`${elementUrl(elementId)}/restore`, { method: "POST", body: JSON.stringify({ version_id: versionId }) }));

  /** Une valeur ajoutée à la main se corrige par une nouvelle version, et se retire par une version « rejetée ». */
  const revise = (target: Decidable, value: string, reason: string, status?: "rejeté", field: "value" | "label" = "value") =>
    run(() =>
      apiFetch(`${elementUrl(target.elementId)}/versions`, {
        method: "POST",
        body: JSON.stringify({ value: { [field]: value }, reason, base_version_id: target.versionId, validation_status: status }),
      }),
    );

  const annotate = (annotation: { definitionId: string; value: string; pageId: string; passage?: { start: number; end: number }; zone?: Rect; object?: number }) =>
    run(() =>
      apiFetch(`/api/dossiers/${dossierId}/analyses-dossier/${analysisId()}/elements`, {
        method: "POST",
        body: JSON.stringify({
          kind: "entity",
          value: { value: annotation.value },
          definition_id: annotation.definitionId,
          group_object: annotation.object,
          page_id: annotation.pageId,
          passage: annotation.passage && { char_start: annotation.passage.start, char_end: annotation.passage.end },
          bounding_box: annotation.zone && {
            x_min: annotation.zone.xMin,
            y_min: annotation.zone.yMin,
            x_max: annotation.zone.xMax,
            y_max: annotation.zone.yMax,
          },
        }),
      }),
    );

  /** Classer à la main une page, avec un label de l'analyse. */
  const classify = (label: { id: string; name: string }, pageId: string) =>
    run(() =>
      apiFetch(`/api/dossiers/${dossierId}/analyses-dossier/${analysisId()}/elements`, {
        method: "POST",
        body: JSON.stringify({ kind: "classification", value: { label: label.name }, definition_id: label.id, page_id: pageId }),
      }),
    );

  return { busy, error, decide, lock, unlock, versions, restore, revise, annotate, classify };
}
