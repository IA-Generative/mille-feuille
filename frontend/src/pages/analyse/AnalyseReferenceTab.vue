<script setup lang="ts">
/** Jeu de référence (#743) : ce que le modèle trouve et manque sur des pages relues en entier. Les versions du jeu
 * sont réelles ; les mesures sont encore fictives. */
import { computed, onMounted, ref } from "vue";
import { useRoute } from "vue-router";

import "@/components/quality/reference/reference.css";
import { compareErrors } from "@/components/quality/reference/compare";
import ComparisonRules from "@/components/quality/reference/ComparisonRules.vue";
import ReferenceCompareSwitch from "@/components/quality/reference/ReferenceCompareSwitch.vue";
import ReferenceComparison from "@/components/quality/reference/ReferenceComparison.vue";
import { explainComparison, explainMeasure } from "@/components/quality/reference/explain";
import ReferenceErrors from "@/components/quality/reference/ReferenceErrors.vue";
import ReferenceExplanation from "@/components/quality/reference/ReferenceExplanation.vue";
import ReferenceScores from "@/components/quality/reference/ReferenceScores.vue";
import ReferenceVersions from "@/components/quality/reference/ReferenceVersions.vue";
import { useReferenceSet } from "@/composables/useReferenceSet";
import { useReferenceVersions } from "@/composables/useReferenceVersions";

const route = useRoute();
const { versions, available, selected, busy, error, load, freeze } = useReferenceVersions(() => String(route.params.id));
onMounted(load);
const { compared, earlier, measure, comparison } = useReferenceSet();
const explanation = computed(() =>
  comparison.value ? explainComparison(comparison.value, measure.value) : explainMeasure(measure.value),
);
const errors = computed(() =>
  comparison.value ? compareErrors(comparison.value.errors, measure.value.errors) : measure.value.errors,
);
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
    <p class="reference__preview" role="note">
      <strong>Aperçu</strong> : les chiffres ci-dessous sont inventés, la mesure n'est pas encore calculée.
    </p>
    <ReferenceCompareSwitch v-model="compared" :current="measure.analyseVersion" :earlier="earlier" />

    <ReferenceExplanation :explanation="explanation" />
    <ReferenceComparison v-if="comparison" :before="comparison" :after="measure" />
    <ReferenceScores v-else :rows="measure.scores" />
    <ReferenceErrors :errors="errors" />
    <ComparisonRules />
  </section>
</template>

<style scoped>
.reference {
  display: flex;
  flex-direction: column;
  gap: 1rem;
}

.reference__preview {
  align-self: flex-start;
  margin: 0;
  padding: 0.25rem 0.875rem;
  border-radius: 999px;
  background: var(--background-contrast-info);
  font-size: 0.8125rem;
}
</style>
