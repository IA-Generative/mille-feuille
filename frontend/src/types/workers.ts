/** Présence des workers (épique #629) : ce que chaque instance publie, et l'état de chaque capacité. */

export type WorkerState = "available" | "busy" | "degraded" | "absent" | "unknown";

export type Capability =
  | "text_extraction"
  | "classification"
  | "entity_extraction"
  | "document_render"
  | "template_inspection"
  | "ocr_layout"
  | "ocr_text"
  | "ocr_table"
  | "image_description";

/** La fiche d'une instance, telle qu'elle la publie. */
export interface WorkerPresence {
  instanceId: string;
  worker: string;
  version: string;
  description: string;
  capabilities: Capability[];
  queues: string[];
  models: string[];
  concurrency: number;
  activeTasks: number;
  startedAt: string;
  lastBeatAt: string;
}

export type WorkerInstance = WorkerPresence & { state: Extract<WorkerState, "available" | "busy" | "degraded"> };

export interface CapabilityStatus {
  capability: Capability;
  state: WorkerState;
  instances: WorkerInstance[];
}

export const CAPABILITY_LABELS: Record<Capability, string> = {
  text_extraction: "Extraction du texte",
  classification: "Classification des pages",
  entity_extraction: "Extraction des entités",
  document_render: "Génération des documents",
  template_inspection: "Contrôle des modèles de document",
  ocr_layout: "Mise en page des scans",
  ocr_text: "Lecture du texte des scans",
  ocr_table: "Lecture des tableaux",
  image_description: "Description des images",
};

/** Chaque état a un libellé et un pictogramme : la couleur seule ne dit rien. */
export const WORKER_STATES: Record<WorkerState, { label: string; icon: string; badge: string; meaning: string }> = {
  available: { label: "Disponible", icon: "ri-checkbox-circle-line", badge: "fr-badge--success", meaning: "Prêt à traiter." },
  busy: { label: "Occupé", icon: "ri-time-line", badge: "fr-badge--info", meaning: "Les demandes attendent leur tour." },
  degraded: {
    label: "Dégradé",
    icon: "ri-error-warning-line",
    badge: "fr-badge--warning",
    meaning: "Les dernières tâches ont échoué.",
  },
  absent: { label: "Absent", icon: "ri-close-circle-line", badge: "fr-badge--error", meaning: "Aucune instance ne répond." },
  unknown: { label: "Inconnu", icon: "ri-question-line", badge: "", meaning: "L'état ne peut pas être lu." },
};
