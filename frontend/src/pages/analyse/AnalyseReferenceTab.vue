<script setup lang="ts">
/** Jeu de référence (#743) : ce que le modèle trouve et manque sur des pages relues en entier. Sur données fictives. */
import { computed, ref } from "vue";

import { compareErrors } from "@/components/quality/reference/compare";
import ComparisonRules from "@/components/quality/reference/ComparisonRules.vue";
import ReferenceComparison from "@/components/quality/reference/ReferenceComparison.vue";
import { explainComparison, explainMeasure } from "@/components/quality/reference/explain";
import ReferenceErrors from "@/components/quality/reference/ReferenceErrors.vue";
import ReferenceExplanation from "@/components/quality/reference/ReferenceExplanation.vue";
import ReferenceScores from "@/components/quality/reference/ReferenceScores.vue";
import ReferenceVersions from "@/components/quality/reference/ReferenceVersions.vue";
import { useReferenceSet } from "@/composables/useReferenceSet";

const { versions, available, selected, compared, earlier, measure, comparison, freeze } = useReferenceSet();
const explanation = computed(() =>
  comparison.value ? explainComparison(comparison.value, measure.value) : explainMeasure(measure.value),
);
const errors = computed(() =>
  comparison.value ? compareErrors(comparison.value.errors, measure.value.errors) : measure.value.errors,
);
const announce = ref("");

function onFreeze() {
  freeze();
  announce.value = `Version ${selected.value} figée (aperçu : rien n'est enregistré).`;
}
</script>

<template>
  <section class="reference">
    <p class="reference__preview" role="note">
      <strong>Aperçu</strong> : ces chiffres sont inventés et rien n'est enregistré.
    </p>
    <ReferenceVersions v-model="selected" :versions="versions" :available="available" @freeze="onFreeze" />
    <p class="fr-sr-only" aria-live="polite">{{ announce }}</p>

    <div class="reference__compare">
      <label class="fr-label" for="reference-compare">
        Chiffres de la version {{ measure.analyseVersion }} de l'analyse. Comparer avec
      </label>
      <select id="reference-compare" v-model="compared" class="fr-select">
        <option value="">Rien</option>
        <option v-for="v in earlier" :key="v" :value="v">Version {{ v }}</option>
      </select>
    </div>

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
  margin: 0;
  padding: 0.5rem 0.875rem;
  border: 1px dashed var(--border-plain-grey);
  border-radius: 0.75rem;
  font-size: 0.875rem;
}

.reference__compare {
  max-width: 22rem;
}
</style>
