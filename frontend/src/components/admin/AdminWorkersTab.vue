<script setup lang="ts">
/** Administration > Workers (maquette, #630) : ce que la plateforme sait traiter en ce moment. */
import WorkerCapabilityCard from "@/components/admin/workers/WorkerCapabilityCard.vue";
import { useWorkers } from "@/composables/useWorkers";

const { capabilities, unreadable } = useWorkers();
</script>

<template>
  <section class="workers">
    <h2 class="fr-h4 fr-mb-0">
      <VIcon name="ri-server-line" class="fr-mr-1w" />
      Workers
    </h2>
    <div class="fr-alert fr-alert--info fr-alert--sm" role="note">
      <p>Maquette : les instances affichées sont <strong>fictives</strong>.</p>
    </div>
    <div class="fr-checkbox-group fr-checkbox-group--sm">
      <input id="workers-unreadable" v-model="unreadable" type="checkbox" />
      <label class="fr-label" for="workers-unreadable">Maquette : simuler un état illisible</label>
    </div>
    <p class="fr-text--sm fr-mb-0">
      État indicatif : aucune demande n'est refusée parce qu'un worker paraît absent.
    </p>
    <div class="workers__grid">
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

.workers__grid {
  display: grid;
  grid-template-columns: repeat(auto-fill, minmax(18rem, 1fr));
  gap: 0.75rem;
  align-items: start;
}
</style>
