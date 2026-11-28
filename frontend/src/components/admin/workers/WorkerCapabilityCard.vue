<script setup lang="ts">
/** Une capacité : son état, ses instances au dépli, et l'alerte quand leurs versions diffèrent. */
import { computed } from "vue";

import WorkerInstanceRow from "@/components/admin/workers/WorkerInstanceRow.vue";
import WorkerStateBadge from "@/components/admin/workers/WorkerStateBadge.vue";
import { CAPABILITY_LABELS, WORKER_STATES, type CapabilityStatus } from "@/types/workers";

const props = defineProps<{ status: CapabilityStatus }>();

const versions = computed(() => [...new Set(props.status.instances.map((i) => i.version))].sort());
const count = computed(() => {
  const total = props.status.instances.length;
  return `${total} instance${total > 1 ? "s" : ""}`;
});
</script>

<template>
  <article class="capability">
    <header class="capability__header">
      <h3 class="capability__title">{{ CAPABILITY_LABELS[status.capability] }}</h3>
      <WorkerStateBadge :state="status.state" />
    </header>
    <p class="capability__hint">{{ WORKER_STATES[status.state].meaning }}</p>
    <p v-if="status.state !== 'unknown'" class="capability__hint">
      {{ count }}<template v-if="versions.length"> · version {{ versions.join(", ") }}</template>
    </p>
    <p v-if="versions.length > 1" class="capability__warning">
      <VIcon name="ri-alert-line" scale="0.8" aria-hidden="true" /> Versions différentes entre instances.
    </p>
    <details v-if="status.instances.length">
      <summary class="fr-text--sm fr-mb-0">Voir les instances</summary>
      <ul class="capability__instances">
        <WorkerInstanceRow v-for="instance in status.instances" :key="instance.instanceId" :instance="instance" />
      </ul>
    </details>
  </article>
</template>

<style scoped>
.capability {
  display: flex;
  flex-direction: column;
  gap: 0.375rem;
  padding: 1rem 1.25rem;
  border: 1px solid var(--border-default-grey);
  border-radius: 0.75rem;
}

.capability__header {
  display: flex;
  align-items: flex-start;
  justify-content: space-between;
  gap: 0.75rem;
}

.capability__title {
  margin: 0;
  font-size: 0.9375rem;
  line-height: 1.375;
}

.capability__hint,
.capability__warning {
  margin: 0;
  color: var(--text-mention-grey);
  font-size: 0.8125rem;
}

.capability__warning {
  color: var(--text-default-warning);
}

.capability__instances {
  margin: 0.5rem 0 0;
  padding: 0;
  list-style: none;
}
</style>
