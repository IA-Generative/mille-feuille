<script setup lang="ts">
/** Qualité d'une analyse (#102) : où elle se trompe, et l'effet d'un changement de prompt ou de modèle. */
import { computed, onMounted } from "vue";
import { RouterLink, useRoute } from "vue-router";

import DefinitionMetricsTable from "@/components/quality/DefinitionMetricsTable.vue";
import QualityStat from "@/components/quality/QualityStat.vue";
import { useAnalyseMetrics } from "@/composables/useQualityMetrics";

const route = useRoute();
const { metrics, comparison, selected, compared, error, load } = useAnalyseMetrics(() => String(route.params.id));
onMounted(load);

const totals = computed(() => {
  const rows = metrics.value?.definitions ?? [];
  const sum = (key: "results" | "judged" | "correct") => rows.reduce((total, row) => total + row[key], 0);
  return { results: sum("results"), judged: sum("judged"), correct: sum("correct") };
});
const percent = (part: number, total: number) => (total ? `${Math.round((part / total) * 100)} %` : "—");
const number = (value: number | null, unit = "") =>
  value === null ? "—" : `${new Intl.NumberFormat("fr-FR").format(value)}${unit}`;
</script>

<template>
  <section class="quality">
    <div v-if="error" class="fr-alert fr-alert--error fr-alert--sm" role="alert">
      <p>{{ error }}</p>
    </div>
    <p v-else-if="!metrics" class="fr-text--sm" role="status">Calcul des métriques…</p>
    <template v-if="metrics">
    <p v-if="!metrics.versions.length" class="fr-text--sm">Aucun dossier de cette analyse n'a encore été analysé.</p>
    <div class="quality__filters">
      <div>
        <label class="fr-label" for="quality-version">Version de l'analyse</label>
        <select id="quality-version" v-model="selected" class="fr-select">
          <option v-for="version in metrics.versions" :key="version" :value="version">{{ version }}</option>
        </select>
      </div>
      <div>
        <label class="fr-label" for="quality-compare">Comparer avec</label>
        <select id="quality-compare" v-model="compared" class="fr-select">
          <option value="">Aucune</option>
          <option v-for="version in metrics.versions.filter((v) => v !== selected)" :key="version" :value="version">{{ version }}</option>
        </select>
      </div>
    </div>
    <p v-if="metrics.models.length" class="fr-text--xs fr-mb-0">Modèles rencontrés : {{ metrics.models.join(", ") }}</p>

    <div class="quality__stats">
      <QualityStat label="Résultats jugés" :value="percent(totals.judged, totals.results)" :hint="`${totals.judged} sur ${totals.results}`" />
      <QualityStat label="Justes, parmi les jugés" :value="percent(totals.correct, totals.judged)" hint="Un résultat non jugé n'est pas compté juste" />
      <QualityStat label="Dossiers traités" :value="String(metrics.technical.dossiers)" />
    </div>

    <h3 class="fr-h6 fr-mb-0">Par classe et par entité</h3>
    <DefinitionMetricsTable :rows="metrics.definitions" :previous="comparison?.definitions" />

    <h3 class="fr-h6 fr-mb-0">Erreurs fréquentes</h3>
    <p v-if="!metrics.examples.length" class="fr-text--sm">Aucun exemple pour cette version.</p>
    <ul v-else class="quality__examples">
      <li v-for="(example, index) in metrics.examples" :key="index" class="quality__example">
        <strong>{{ example.name }}</strong>
        <span>Modèle : « {{ example.modelValue }} »</span>
        <span>Retenu : « {{ example.retainedValue }} »</span>
        <span class="quality__hint">
          {{ example.documentName }}<template v-if="example.page">, page {{ example.page }}</template> ·
          <RouterLink :to="`/dossiers/${example.dossierId}/analyse`" class="fr-link fr-text--sm">ouvrir le dossier</RouterLink>
        </span>
      </li>
    </ul>

    <details>
      <summary class="fr-text--sm">Fiabilité technique</summary>
      <div class="quality__stats fr-mt-1w">
        <QualityStat label="Étapes en échec" :value="String(metrics.technical.failedSteps)" />
        <QualityStat label="Documents sans texte exploitable" :value="String(metrics.technical.documentsWithoutText)" />
        <QualityStat label="Durée médiane d'un dossier" :value="number(metrics.technical.medianSeconds, ' s')" />
        <QualityStat label="Jetons par dossier" :value="number(metrics.technical.tokensPerDossier)" />
      </div>
    </details>
    </template>
  </section>
</template>

<style scoped>
.quality {
  display: flex;
  flex-direction: column;
  gap: 1rem;
}

.quality__filters {
  display: grid;
  grid-template-columns: repeat(auto-fill, minmax(14rem, 1fr));
  gap: 0.75rem;
  max-width: 32rem;
}

.quality__stats {
  display: grid;
  grid-template-columns: repeat(auto-fill, minmax(12rem, 1fr));
  gap: 0.75rem;
}

.quality__examples {
  display: flex;
  flex-direction: column;
  gap: 0.5rem;
  margin: 0;
  padding: 0;
  list-style: none;
}

.quality__example {
  display: flex;
  flex-direction: column;
  gap: 0.125rem;
  padding: 0.75rem 1rem;
  border: 1px solid var(--border-default-grey);
  border-radius: 0.75rem;
  font-size: 0.875rem;
}

.quality__hint {
  color: var(--text-mention-grey);
  font-size: 0.8125rem;
}
</style>
