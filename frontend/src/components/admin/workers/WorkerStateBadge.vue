<script setup lang="ts">
/** L'état d'une capacité ou d'une instance : pictogramme et libellé, jamais la couleur seule. */
import { WORKER_STATES, type WorkerState } from "@/types/workers";

defineProps<{ state: WorkerState }>();
</script>

<template>
  <span class="fr-badge fr-badge--sm fr-badge--no-icon state-badge" :class="WORKER_STATES[state].badge">
    <VIcon :name="WORKER_STATES[state].icon" scale="0.8" aria-hidden="true" />
    {{ WORKER_STATES[state].label }}
  </span>
</template>

<style scoped>
.state-badge {
  display: inline-flex;
  align-items: center;
  gap: 0.25rem;
}
</style>
