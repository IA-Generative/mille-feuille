import { computed, onUnmounted, ref, watch } from "vue";

import type { Measure } from "@/types/referenceSet";
import { apiFetch, userMessage } from "@/utils/api";

// Les mesures d'une version du jeu (#762, #763) : les lancer, les suivre, et choisir celles qu'on lit.

const POLL_MS = 4000;

const toMeasure = (api: any): Measure => ({
  id: api.id,
  analyseVersion: api.analyse_version,
  status: api.status,
  models: api.models,
  createdAt: api.created_at,
  author: api.created_by_name ?? "",
  total: api.total,
  done: api.done,
  failedPages: api.failed_pages,
  inputTokens: api.input_tokens,
  outputTokens: api.output_tokens,
  scores: api.scores,
  objectsAvailable: api.objects_available ?? true,
  groups: (api.groups ?? []).map((group: any) => ({
    name: group.name,
    objects: { expected: group.expected, found: group.found, missed: group.missed, extra: group.extra },
    fields: group.fields,
    errors: group.errors,
  })),
});

export function useReferenceMeasures(analyseId: () => string, version: () => number | null) {
  /** La plus récente d'abord. */
  const measures = ref<Measure[]>([]);
  const compared = ref("");
  const busy = ref(false);
  const error = ref("");
  const base = () => `/api/analyses/${analyseId()}/reference-set`;
  let timer: ReturnType<typeof setTimeout> | undefined;

  const latest = computed(() => measures.value[0] ?? null);
  const running = computed(() => measures.value.find((m) => m.status === "en_cours") ?? null);
  /** Une par version de l'analyse, la plus récente allée au bout. */
  const measured = computed(() => {
    const done = measures.value.filter((m) => m.status === "terminée" || m.status === "incomplète");
    return done.filter((m, i) => done.findIndex((other) => other.analyseVersion === m.analyseVersion) === i);
  });
  const measure = computed(() => measured.value[0] ?? null);
  const earlier = computed(() => measured.value.slice(1).map((m) => m.analyseVersion));
  const comparison = computed(() => measured.value.slice(1).find((m) => m.analyseVersion === compared.value) ?? null);

  async function load() {
    clearTimeout(timer);
    const number = version();
    if (number === null) return;
    try {
      const data = await apiFetch<any[]>(`${base()}/versions/${number}/measures`);
      if (version() !== number) return;
      measures.value = data.map(toMeasure);
      error.value = "";
    } catch (e) {
      error.value = userMessage(e, "Impossible de charger les mesures.");
    }
    if (running.value) timer = setTimeout(load, POLL_MS);
  }

  async function act(url: () => string, failure: string) {
    if (busy.value) return;
    busy.value = true;
    error.value = "";
    try {
      await apiFetch(url(), { method: "POST" });
      await load();
    } catch (e) {
      error.value = userMessage(e, failure);
    } finally {
      busy.value = false;
    }
  }

  const launch = () => act(() => `${base()}/versions/${version()}/measures`, "La mesure n'a pas pu être lancée.");
  const stop = () => act(() => `${base()}/measures/${running.value?.id}/stop`, "La mesure n'a pas pu être arrêtée.");

  watch(
    version,
    () => {
      measures.value = [];
      compared.value = "";
      void load();
    },
    { immediate: true },
  );
  onUnmounted(() => clearTimeout(timer));

  return { measures, latest, running, measure, earlier, compared, comparison, busy, error, load, launch, stop };
}
