<script setup lang="ts">
// Mesurer : relancer les modèles sur les pages du jeu, suivre, arrêter, et dire ce que la dernière tentative a coûté
// ou manqué.
import type { Measure } from "@/types/referenceSet";

defineProps<{ latest: Measure | null; running: Measure | null; busy?: boolean }>();
const emit = defineEmits<{ launch: []; stop: [] }>();

const count = (n: number) => n.toLocaleString("fr-FR");
const day = (iso: string) => new Date(iso).toLocaleDateString("fr-FR");
</script>

<template>
  <div class="rr rf-card">
    <div class="rr__state" aria-live="polite">
      <template v-if="running">
        <span class="rf-label">Mesure de {{ running.analyseVersion }} en cours</span>
        <progress class="rr__bar" :value="running.done" :max="running.total" aria-label="Avancement de la mesure" />
        <span class="rf-hint">{{ running.done }} / {{ running.total }} page(s) traitée(s)</span>
      </template>
      <template v-else-if="latest">
        <span class="rf-label">Dernière mesure : {{ latest.analyseVersion }}, le {{ day(latest.createdAt) }}</span>
        <span v-if="latest.status === 'échec'" class="rr__bad">Échec : elle n'a pas pu aller au bout.</span>
        <span v-else-if="latest.status === 'arrêtée'" class="rr__bad">Arrêtée : ses chiffres ne sont pas montrés.</span>
        <span v-else-if="latest.status === 'incomplète'" class="rr__bad">
          Incomplète : {{ latest.failedPages }} page(s) en échec, qui ne comptent pas.
        </span>
        <span class="rf-hint">
          {{ latest.models.join(", ") || "Modèle non renseigné" }} · {{ count(latest.inputTokens) }} jetons en entrée,
          {{ count(latest.outputTokens) }} en sortie
        </span>
      </template>
      <span v-else class="rf-hint">Cette version du jeu n'a pas encore été mesurée.</span>
    </div>
    <button v-if="running" type="button" class="rr__button rr__button--stop" :disabled="busy" @click="emit('stop')">
      Arrêter
    </button>
    <button v-else type="button" class="rr__button" :disabled="busy" @click="emit('launch')">
      Mesurer la version en cours
    </button>
  </div>
</template>

<style scoped>
.rr {
  display: flex;
  flex-wrap: wrap;
  align-items: center;
  justify-content: space-between;
  gap: 1rem;
  padding: 1rem 1.25rem;
}

.rr__state {
  display: flex;
  flex: 1;
  flex-direction: column;
  gap: 0.25rem;
}

.rr__bar {
  width: min(20rem, 100%);
}

.rr__bad {
  font-size: 0.875rem;
  color: var(--text-default-error);
}

.rr__button {
  padding: 0.5rem 1.125rem;
  border-radius: 999px;
  background: var(--background-action-high-blue-france);
  color: var(--text-inverted-blue-france);
  font-size: 0.875rem;
  font-weight: 500;
}

.rr__button:hover:not(:disabled) {
  background-color: var(--background-action-high-blue-france-hover);
}

.rr__button--stop,
.rr__button--stop:hover:not(:disabled) {
  background-color: var(--background-contrast-grey);
  color: var(--text-default-grey);
}

.rr__button:disabled {
  opacity: 0.5;
}
</style>
