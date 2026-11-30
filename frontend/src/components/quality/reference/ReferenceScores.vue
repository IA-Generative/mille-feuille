<script setup lang="ts">
// Les trois taux d'ensemble, puis le détail par classe et par entité avec le nombre de cas derrière chaque chiffre.
import { computed } from "vue";

import QualityStat from "@/components/quality/QualityStat.vue";
import { percent, scores, total } from "@/components/quality/reference/scores";
import type { DefinitionScore } from "@/types/referenceSet";

const props = defineProps<{ rows: DefinitionScore[]; previous?: DefinitionScore[] | null }>();

const overall = computed(() => scores(total(props.rows)));
const expected = computed(() => {
  const sum = total(props.rows);
  return sum.right + sum.missed;
});
// Les moins bons d'abord.
const sorted = computed(() => [...props.rows].sort((a, b) => (scores(a).f1 ?? 1) - (scores(b).f1 ?? 1)));

function trend(row: DefinitionScore) {
  const old = props.previous?.find((p) => p.kind === row.kind && p.name === row.name);
  const now = scores(row).f1;
  const then = old ? scores(old).f1 : null;
  if (now === null || then === null) return "—";
  const diff = Math.round((now - then) * 100);
  return diff === 0 ? "=" : diff > 0 ? `+${diff} pts` : `${diff} pts`;
}
</script>

<template>
  <div class="rs">
    <div class="rs__stats">
      <QualityStat label="Précision" :value="percent(overall.precision)" hint="Parmi ce que le modèle trouve, la part juste" />
      <QualityStat label="Rappel" :value="percent(overall.recall)" :hint="`Parmi les ${expected} attendus, la part trouvée`" />
      <QualityStat label="F1" :value="percent(overall.f1)" hint="Les deux réunis" />
    </div>

    <div class="fr-table fr-table--sm fr-mb-0">
      <table>
        <caption class="fr-sr-only">Mesures par classe et par entité</caption>
        <thead>
          <tr>
            <th scope="col">Classe ou entité</th>
            <th scope="col">Précision</th>
            <th scope="col">Rappel</th>
            <th scope="col">F1</th>
            <th v-if="previous" scope="col">Écart de F1</th>
            <th scope="col">Justes</th>
            <th scope="col">En trop</th>
            <th scope="col">Manqués</th>
          </tr>
        </thead>
        <tbody>
          <tr v-for="row in sorted" :key="row.kind + row.name">
            <th scope="row">
              {{ row.name }}
              <span class="rs__kind">
                {{ row.kind === "classification" ? "classe" : "entité" }}{{ row.removed ? " · retirée de l'analyse" : "" }}
              </span>
            </th>
            <td>{{ percent(scores(row).precision) }}</td>
            <td>{{ percent(scores(row).recall) }}</td>
            <td>{{ percent(scores(row).f1) }}</td>
            <td v-if="previous">{{ trend(row) }}</td>
            <td>{{ row.right }}</td>
            <td>{{ row.extra }}</td>
            <td>{{ row.missed }}</td>
          </tr>
        </tbody>
      </table>
    </div>
  </div>
</template>

<style scoped>
.rs {
  display: flex;
  flex-direction: column;
  gap: 1rem;
}

.rs__stats {
  display: grid;
  grid-template-columns: repeat(auto-fill, minmax(12rem, 1fr));
  gap: 0.75rem;
}

.rs__kind {
  display: block;
  font-size: 0.75rem;
  font-weight: 400;
  color: var(--text-mention-grey);
}
</style>
