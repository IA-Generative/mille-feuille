/**
 * Maquette (#630) : données FICTIVES au format du contrat de l'épique #629. L'API (#632) remplacera ce fichier et
 * calculera les états.
 */
import { computed, ref } from "vue";

import { CAPABILITY_LABELS, type Capability, type CapabilityStatus, type WorkerInstance } from "@/types/workers";

const ago = (seconds: number) => new Date(Date.now() - seconds * 1000).toISOString();

function instance(
  worker: string,
  pod: string,
  capabilities: Capability[],
  extra: Partial<WorkerInstance> = {},
): WorkerInstance {
  return {
    instanceId: `celery@millefeuille-worker-${pod}`,
    worker,
    version: "0.80.0",
    description: "",
    capabilities,
    queues: [worker],
    models: [],
    concurrency: 2,
    activeTasks: 0,
    startedAt: ago(7200),
    lastBeatAt: ago(8),
    state: "available",
    ...extra,
  };
}

const INSTANCES: WorkerInstance[] = [
  instance("document_process", "document-7d9f", ["text_extraction"], { activeTasks: 1 }),
  instance("document_process", "document-b41c", ["text_extraction"], { version: "0.79.0" }),
  instance("classification", "classification-5e2a", ["classification"], {
    activeTasks: 2,
    state: "busy",
    models: ["clip-ViT-B-32"],
  }),
  instance("extraction", "extraction-9a07", ["entity_extraction"], { state: "degraded", models: ["gliner2.5"] }),
  instance("document_render", "render-3c88", ["document_render", "template_inspection"]),
  instance("ocr", "ocr-1f5b", ["ocr_text"], { models: ["PP-OCRv6 tiny"] }),
  instance("ocr_layout", "ocr-layout-8d10", ["ocr_layout"], { activeTasks: 1 }),
  instance("ocr_vision", "ocr-vision-2b6e", ["image_description"]),
  // Aucune instance de « ocr_table » : la capacité doit apparaître absente.
];

/** Une capacité est disponible dès qu'une instance l'est ; dégradée seulement si toutes le sont. */
export function capabilityState(instances: WorkerInstance[]): CapabilityStatus["state"] {
  if (!instances.length) return "absent";
  if (instances.some((i) => i.state === "available")) return "available";
  return instances.some((i) => i.state === "busy") ? "busy" : "degraded";
}

export function useWorkers() {
  /** Maquette : pour voir l'écran quand Redis est illisible. */
  const unreadable = ref(false);
  const capabilities = computed<CapabilityStatus[]>(() =>
    (Object.keys(CAPABILITY_LABELS) as Capability[]).map((capability) => {
      if (unreadable.value) return { capability, state: "unknown", instances: [] };
      const instances = INSTANCES.filter((i) => i.capabilities.includes(capability));
      return { capability, state: capabilityState(instances), instances };
    }),
  );
  return { capabilities, unreadable };
}
