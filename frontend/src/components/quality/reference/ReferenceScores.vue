<script setup lang="ts">
// Une version seule : les trois taux d'ensemble, puis le détail avec le nombre de cas derrière chaque chiffre.
import { computed } from "vue";

import QualityStat from "@/components/quality/QualityStat.vue";
import { percent, scores, total } from "@/components/quality/reference/scores";
import type { DefinitionScore } from "@/types/referenceSet";

const props = defineProps<{ rows: DefinitionScore[] }>();

const covered = computed(() => props.rows.filter((r) => r.covered));
const overall = computed(() => scores(total(covered.value)));
const expected = computed(() => {
  const sum = total(covered.value);
  return sum.right + sum.missed;
});
// Les moins bons d'abord, les non couverts à la fin.
const sorted = computed(() =>
  [...props.rows].sort((a, b) => Number(b.covered) - Number(a.covered) || (scores(a).f1 ?? 1) - (scores(b).f1 ?? 1)),
);
const kind = (row: DefinitionScore) => (row.kind === "classification" ? "classe" : "entité");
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
            <th scope="col">Justes</th>
            <th scope="col">En trop</th>
            <th scope="col">Manqués</th>
          </tr>
        </thead>
        <tbody>
          <tr v-for="row in sorted" :key="row.id">
            <th scope="row">
              {{ row.name }}
              <span class="rs__kind">{{ kind(row) }}</span>
            </th>
            <template v-if="row.covered">
              <td>{{ percent(scores(row).precision) }}</td>
              <td>{{ percent(scores(row).recall) }}</td>
              <td>{{ percent(scores(row).f1) }}</td>
              <td>{{ row.right }}</td>
              <td>{{ row.extra }}</td>
              <td>{{ row.missed }}</td>
            </template>
            <td v-else colspan="6" class="rs__kind">Non couverte : aucune page vérifiée depuis son ajout.</td>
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
