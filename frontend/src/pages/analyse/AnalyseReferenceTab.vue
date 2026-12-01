<script setup lang="ts">
/** Jeu de référence (#743) : ce que le modèle trouve et manque sur des pages relues en entier. */
import { computed, onMounted, ref } from "vue";
import { useRoute } from "vue-router";

import "@/components/quality/reference/reference.css";
import ComparisonRules from "@/components/quality/reference/ComparisonRules.vue";
import ReferenceCompareSwitch from "@/components/quality/reference/ReferenceCompareSwitch.vue";
import ReferenceComparison from "@/components/quality/reference/ReferenceComparison.vue";
import { explainComparison, explainMeasure } from "@/components/quality/reference/explain";
import ReferenceErrors from "@/components/quality/reference/ReferenceErrors.vue";
import ReferenceExplanation from "@/components/quality/reference/ReferenceExplanation.vue";
import ReferenceObjects from "@/components/quality/reference/ReferenceObjects.vue";
import ReferenceRun from "@/components/quality/reference/ReferenceRun.vue";
import ReferenceScores from "@/components/quality/reference/ReferenceScores.vue";
import ReferenceVersions from "@/components/quality/reference/ReferenceVersions.vue";
import { useReferenceErrors } from "@/composables/useReferenceErrors";
import { useReferenceMeasures } from "@/composables/useReferenceMeasures";
import { useReferenceVersions } from "@/composables/useReferenceVersions";

const route = useRoute();
const analyseId = () => String(route.params.id);
const { versions, available, selected, busy, error, load, freeze } = useReferenceVersions(analyseId);
onMounted(load);
const run = useReferenceMeasures(analyseId, () => selected.value);
const { measure, comparison, earlier, compared, latest, running } = run;
const errors = useReferenceErrors(
  analyseId,
  () => measure.value?.id ?? null,
  () => comparison.value?.id ?? null,
);
const { items, total, hidden, counts, type, pageIndex, pageSize } = errors;

const explanation = computed(() => {
  if (!measure.value) return null;
  return comparison.value
    ? explainComparison(comparison.value, measure.value, counts.value)
    : explainMeasure(measure.value);
});
const announce = ref("");

async function onFreeze() {
  announce.value = "";
  const number = await freeze();
  if (number !== null) announce.value = `Version ${number} figée.`;
}
</script>

<template>
  <section class="reference">
    <ReferenceVersions
      v-if="versions && available"
      v-model="selected"
      :versions="versions"
      :available="available"
      :busy="busy"
      @freeze="onFreeze"
    />
    <p v-if="error" class="fr-error-text" role="alert">{{ error }}</p>
    <p class="fr-sr-only" aria-live="polite">{{ announce }}</p>
    <ReferenceRun
      v-if="selected !== null"
      :latest="latest"
      :running="running"
      :busy="run.busy.value"
      @launch="run.launch"
      @stop="run.stop"
    />
    <p v-if="run.error.value || errors.error.value" class="fr-error-text" role="alert">
      {{ run.error.value || errors.error.value }}
    </p>

    <template v-if="measure && explanation">
      <ReferenceCompareSwitch
        v-if="earlier.length"
        v-model="compared"
        :current="measure.analyseVersion"
        :earlier="earlier"
      />
      <ReferenceExplanation :explanation="explanation" />
      <ReferenceComparison v-if="comparison" :before="comparison" :after="measure" />
      <ReferenceScores v-else :rows="measure.scores" />
      <ReferenceErrors
        v-model:type="type"
        v-model:page-index="pageIndex"
        v-model:page-size="pageSize"
        :errors="items"
        :total="total"
        :hidden="hidden"
        :counts="comparison ? counts : null"
      />
      <p v-if="measure.objectsAvailable === false" class="fr-info-text">
        Mesure par objet : cette version du jeu a été figée avant que les objets soient retenus. Figez-en une nouvelle.
      </p>
      <ReferenceObjects
        v-else-if="measure.groups?.length"
        :analyse-id="analyseId()"
        :measure-id="measure.id"
        :groups="measure.groups"
      />
      <ComparisonRules />
    </template>
  </section>
</template>

<style scoped>
.reference {
  display: flex;
  flex-direction: column;
  gap: 1rem;
}
</style>
