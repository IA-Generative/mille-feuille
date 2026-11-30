<script setup lang="ts">
// L'évolution d'une version du jeu à l'autre, pour l'ensemble ou pour une classe ou une entité.
import { computed, ref } from "vue";

import EvolutionChart from "@/components/quality/reference/EvolutionChart.vue";
import { percent, scores, total } from "@/components/quality/reference/scores";
import type { HistoryPoint } from "@/types/referenceSet";

const props = defineProps<{ points: HistoryPoint[] }>();

const chosen = ref("");
const names = computed(() => [...new Set(props.points.flatMap((p) => p.scores.map((s) => s.name)))]);

const day = (iso: string) => new Date(iso).toLocaleDateString("fr-FR", { day: "2-digit", month: "2-digit" });
const rows = computed(() =>
  props.points.map(({ version, scores: all }) => {
    const kept = chosen.value ? all.filter((s) => s.name === chosen.value) : all;
    // Absente de cette version : pas de point, plutôt qu'un zéro.
    return { version, label: `n° ${version.number} · ${day(version.createdAt)}`, ...scores(total(kept)) };
  }),
);
const labels = computed(() => rows.value.map((r) => r.label));
const series = computed(() => [
  { name: "Précision", values: rows.value.map((r) => r.precision) },
  { name: "Rappel", values: rows.value.map((r) => r.recall) },
  { name: "F1", values: rows.value.map((r) => r.f1) },
]);
</script>

<template>
  <section class="ev" aria-labelledby="reference-evolution">
    <h3 id="reference-evolution" class="fr-h6 fr-mb-0">Évolution</h3>
    <p v-if="points.length < 2" class="ev__hint">Il faut au moins deux versions du jeu pour voir une évolution.</p>
    <template v-else>
      <div class="ev__pick">
        <label class="fr-label" for="reference-evolution-of">Pour</label>
        <select id="reference-evolution-of" v-model="chosen" class="fr-select">
          <option value="">L'ensemble</option>
          <option v-for="name in names" :key="name" :value="name">{{ name }}</option>
        </select>
      </div>
      <EvolutionChart :labels="labels" :series="series" :title="`Précision, rappel et F1 par version du jeu : ${chosen || 'ensemble'}`" />
      <p class="ev__hint">
        Le jeu grandit d'une version à l'autre : un écart peut venir des pages ajoutées autant que du modèle.
      </p>
      <details class="ev__table">
        <summary>Voir les chiffres</summary>
        <div class="fr-table fr-table--sm fr-mb-0">
          <table>
            <caption class="fr-sr-only">Évolution par version du jeu</caption>
            <thead>
              <tr>
                <th scope="col">Version</th>
                <th scope="col">Pages du jeu</th>
                <th scope="col">Précision</th>
                <th scope="col">Rappel</th>
                <th scope="col">F1</th>
              </tr>
            </thead>
            <tbody>
              <tr v-for="row in rows" :key="row.label">
                <th scope="row">{{ row.label }}</th>
                <td>{{ row.version.pages }}</td>
                <td>{{ percent(row.precision) }}</td>
                <td>{{ percent(row.recall) }}</td>
                <td>{{ percent(row.f1) }}</td>
              </tr>
            </tbody>
          </table>
        </div>
      </details>
    </template>
  </section>
</template>

<style scoped>
.ev {
  display: flex;
  flex-direction: column;
  gap: 0.75rem;
}

.ev__pick {
  max-width: 18rem;
}

.ev__hint {
  margin: 0;
  font-size: 0.8125rem;
  color: var(--text-mention-grey);
}

.ev__table {
  font-size: 0.875rem;
}
</style>
