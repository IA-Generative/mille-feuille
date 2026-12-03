<script setup lang="ts">
import { computed, onMounted, ref, watch } from "vue";

import AppModal from "@/components/AppModal.vue";
import { asText, durationLabel, filterLines, useDossierLogs, type LogFilter } from "@/composables/useDossierLogs";
import { useLiveRefresh } from "@/composables/useLiveRefresh";

// Journal de chaque tâche du dossier, pour le débogage (administrateurs). Relu en direct tant qu'une tâche tourne.
const props = defineProps<{ dossierId: string }>();
const emit = defineEmits<{ close: [] }>();

const { tasks, extractions, history, isLoading, error, running, load } = useDossierLogs(props.dossierId);
// "" : l'exécution en cours (avec l'extraction de texte des documents) ; sinon une exécution précédente.
const runId = ref("");
const shown = computed(() => {
  const past = history.value.find((run) => run.id === runId.value);
  return past ? past.tasks : [...extractions.value, ...tasks.value];
});
const filter = ref<LogFilter>("all");
// "" : toutes les tâches ; sinon l'identifiant de la seule tâche affichée.
const taskId = ref("");
const visible = computed(() => (taskId.value ? shown.value.filter((task) => task.id === taskId.value) : shown.value));
// Une autre exécution n'a pas les mêmes tâches : on revient à « Toutes » si celle choisie n'y est plus.
watch(shown, (list) => {
  if (taskId.value && !list.some((task) => task.id === taskId.value)) taskId.value = "";
});
const copied = ref(false);

onMounted(load);
useLiveRefresh(() => running.value, load);

async function copy() {
  await navigator.clipboard.writeText(asText(visible.value, filter.value));
  copied.value = true;
}

const actions = computed(() => [
  { label: copied.value ? "Copié" : "Copier", disabled: !visible.value.length, onClick: copy },
  { label: "Fermer", secondary: true, onClick: () => emit("close") },
]);

const STATUS_LABELS = { en_attente: "En attente", en_cours: "En cours", terminé: "Terminé", échec: "Échec" } as const;
const STATUS_TYPES = { en_attente: "new", en_cours: "info", terminé: "success", échec: "error" } as const;
const time = (iso: string) => new Date(iso).toLocaleTimeString("fr-FR");
const dateTime = (iso?: string) => (iso ? new Date(iso).toLocaleString("fr-FR", { dateStyle: "short", timeStyle: "short" }) : "");
</script>

<template>
  <AppModal :opened="true" title="Journal des tâches" icon="ri-terminal-box-line" size="xl" :actions="actions" @close="emit('close')">
    <label v-if="history.length" class="dl__filter">
      <span>Exécution</span>
      <select v-model="runId" class="fr-select" @change="copied = false">
        <option value="">Dernière</option>
        <option v-for="run in history" :key="run.id" :value="run.id">Du {{ dateTime(run.startedAt) }}</option>
      </select>
    </label>
    <label v-if="shown.length > 1" class="dl__filter">
      <span>Tâche</span>
      <select v-model="taskId" class="fr-select" @change="copied = false">
        <option value="">Toutes</option>
        <option v-for="task in shown" :key="task.id" :value="task.id">{{ task.label }}</option>
      </select>
    </label>
    <label class="dl__filter">
      <span>Afficher</span>
      <select v-model="filter" class="fr-select" @change="copied = false">
        <option value="all">Tout</option>
        <option value="warnings">Avertissements et erreurs</option>
        <option value="errors">Erreurs seulement</option>
      </select>
    </label>

    <DsfrAlert v-if="error" alert type="error" small :description="error" class="fr-mb-2w" />
    <p v-if="isLoading" class="dl__muted" role="status">Chargement…</p>
    <p v-else-if="!shown.length && !error" class="dl__muted">Aucune tâche : ce dossier n'a pas encore été lancé.</p>

    <section v-for="task in visible" :key="task.id" class="dl__task">
      <header class="dl__head">
        <h3 class="dl__title">{{ task.label }}</h3>
        <DsfrBadge :label="STATUS_LABELS[task.status]" :type="STATUS_TYPES[task.status]" small />
        <span v-if="task.startedAt" class="dl__muted">{{ time(task.startedAt) }} · {{ durationLabel(task) }}</span>
      </header>
      <ol v-if="filterLines(task.lines, filter).length" class="dl__lines">
        <li v-for="line in filterLines(task.lines, filter)" :key="line.id" :class="`dl__line dl__line--${line.level}`">
          <span class="dl__time">{{ time(line.createdAt) }}</span>
          <span class="dl__level">{{ line.level }}</span>
          <span class="dl__message">{{ line.message }}</span>
        </li>
      </ol>
      <p v-else class="dl__muted">Aucune ligne.</p>
    </section>
  </AppModal>
</template>

<style scoped>
.dl__filter {
  display: flex;
  align-items: center;
  gap: 0.75rem;
  margin-bottom: 1rem;
}

.dl__filter select {
  width: auto;
  margin: 0;
}

.dl__task {
  margin-bottom: 1.25rem;
}

.dl__head {
  display: flex;
  flex-wrap: wrap;
  align-items: center;
  gap: 0.75rem;
  margin-bottom: 0.5rem;
}

.dl__title {
  margin: 0;
  font-size: 1rem;
}

.dl__muted {
  margin: 0;
  font-size: 0.8125rem;
  color: var(--text-mention-grey);
}

.dl__lines {
  list-style: none;
  margin: 0;
  padding: 0.5rem 0.75rem;
  border-radius: 0.5rem;
  background: var(--background-alt-grey);
  font-family: monospace;
  font-size: 0.8125rem;
}

.dl__line {
  display: flex;
  gap: 0.75rem;
  padding: 0.125rem 0;
}

.dl__time,
.dl__level {
  flex: none;
  color: var(--text-mention-grey);
}

.dl__level {
  width: 4.5rem;
}

.dl__message {
  overflow-wrap: anywhere;
  white-space: pre-wrap;
}

.dl__line--warning .dl__level,
.dl__line--warning .dl__message {
  color: var(--text-default-warning);
}

.dl__line--error .dl__level,
.dl__line--error .dl__message {
  color: var(--text-default-error);
}
</style>
