/** La présence des workers (épique #629) : le détail pour l'administration, les seuls problèmes pour les utilisateurs. */
import { onMounted, onScopeDispose, ref, shallowRef, watch, type Ref } from "vue";

import type { Capability, CapabilityStatus, WorkerInstance, WorkerState } from "@/types/workers";
import { apiFetch, userMessage } from "@/utils/api";

export const REFRESH_MS = 20_000;

const mapInstance = (api: any): WorkerInstance => ({
  instanceId: api.instance_id,
  worker: api.worker,
  version: api.version,
  description: api.description,
  capabilities: api.capabilities,
  queues: api.queues,
  models: api.models,
  concurrency: api.concurrency,
  activeTasks: api.active_tasks,
  startedAt: api.started_at,
  lastBeatAt: api.last_beat_at,
  state: api.state,
});

/** Rafraîchi toutes les 20 s tant que la page est affichée (`active`). */
export function useWorkers(active: Ref<boolean>) {
  const capabilities = shallowRef<CapabilityStatus[] | null>(null);
  const error = ref("");
  let timer: ReturnType<typeof setTimeout> | undefined;
  // Numéro de la dernière demande : une réponse dépassée est ignorée.
  let latest = 0;

  async function load() {
    clearTimeout(timer);
    const request = ++latest;
    try {
      const data = await apiFetch<any[]>("/api/admin/workers");
      if (request !== latest) return;
      capabilities.value = data.map((c) => ({
        capability: c.capability,
        state: c.state,
        instances: c.instances.map(mapInstance),
      }));
      error.value = "";
    } catch (failure) {
      if (request !== latest) return;
      error.value = userMessage(failure, "L'état des workers n'a pas pu être lu.");
    }
    if (active.value) timer = setTimeout(load, REFRESH_MS);
  }

  function stop() {
    latest++;
    clearTimeout(timer);
  }

  watch(active, (shown) => (shown ? load() : stop()), { immediate: true });
  onScopeDispose(stop);

  return { capabilities, error, reload: load };
}

/** Les capacités à signaler parmi celles données. Un échec ne dit rien : le message n'est qu'une aide. */
export function useCapabilityNotices(wanted: Capability[]) {
  const problems = ref<{ capability: Capability; state: WorkerState }[]>([]);
  onMounted(async () => {
    try {
      const data = await apiFetch<{ capability: Capability; state: WorkerState }[]>("/api/workers/capabilities");
      problems.value = data.filter((c) => wanted.includes(c.capability) && (c.state === "absent" || c.state === "degraded"));
    } catch {
      problems.value = [];
    }
  });
  return { problems };
}
