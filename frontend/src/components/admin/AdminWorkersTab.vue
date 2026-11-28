<script setup lang="ts">
/** Administration > Workers : ce que la plateforme sait traiter en ce moment (épique #629). */
import { toRef } from "vue";

import WorkerCapabilityCard from "@/components/admin/workers/WorkerCapabilityCard.vue";
import { useWorkers } from "@/composables/useWorkers";

const props = defineProps<{ active: boolean }>();
const { capabilities, error, reload } = useWorkers(toRef(props, "active"));
</script>

<template>
  <section class="workers">
    <div class="workers__header">
      <h2 class="fr-h4 fr-mb-0">
        <VIcon name="ri-server-line" class="fr-mr-1w" />
        Workers
      </h2>
      <DsfrButton label="Rafraîchir" tertiary size="sm" @click="reload" />
    </div>
    <p class="fr-text--sm fr-mb-0">
      État indicatif, relu toutes les 20 secondes : aucune demande n'est refusée parce qu'un worker paraît absent.
    </p>
    <div v-if="error" class="fr-alert fr-alert--error fr-alert--sm" role="alert">
      <p>{{ error }}</p>
    </div>
    <p v-if="!capabilities && !error" class="fr-text--sm" role="status">Lecture de l'état des workers…</p>
    <div v-if="capabilities" class="workers__grid">
      <WorkerCapabilityCard v-for="status in capabilities" :key="status.capability" :status="status" />
    </div>
  </section>
</template>

<style scoped>
.workers {
  display: flex;
  flex-direction: column;
  gap: 1rem;
}

.workers__header {
  display: flex;
  align-items: center;
  justify-content: space-between;
  gap: 0.75rem;
}

.workers__grid {
  display: grid;
  grid-template-columns: repeat(auto-fill, minmax(18rem, 1fr));
  gap: 0.75rem;
  align-items: start;
}
</style>
