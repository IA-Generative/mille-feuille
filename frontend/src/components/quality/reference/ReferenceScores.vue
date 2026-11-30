<script setup lang="ts">
// Une version seule : les trois taux d'ensemble, puis le détail avec le nombre de cas derrière chaque chiffre.
import { computed } from "vue";

import PaginationBar from "@/components/PaginationBar.vue";
import { percent, scores, total } from "@/components/quality/reference/scores";
import { useListView } from "@/composables/useListView";
import type { DefinitionScore } from "@/types/referenceSet";

const props = defineProps<{ rows: DefinitionScore[] }>();

const covered = computed(() => props.rows.filter((r) => r.covered));
const overall = computed(() => scores(total(covered.value)));
const expected = computed(() => {
  const sum = total(covered.value);
  return sum.right + sum.missed;
});
const stats = computed(() => [
  { label: "Précision", value: percent(overall.value.precision), hint: "Parmi ce que le modèle trouve, la part juste" },
  { label: "Rappel", value: percent(overall.value.recall), hint: `Parmi les ${expected.value} attendus, la part trouvée` },
  { label: "F1", value: percent(overall.value.f1), hint: "Les deux réunis" },
]);
// Les moins bons d'abord, les non couverts à la fin.
const sorted = computed(() =>
  [...props.rows].sort((a, b) => Number(b.covered) - Number(a.covered) || (scores(a).f1 ?? 1) - (scores(b).f1 ?? 1)),
);
const { pageIndex, pageSize, paged } = useListView(sorted, (row) => row.name);
const kind = (row: DefinitionScore) => (row.kind === "classification" ? "classe" : "entité");
</script>

<template>
  <div class="rs">
    <dl class="rs__stats rf-card">
      <div v-for="stat in stats" :key="stat.label" class="rs__stat">
        <dt class="rf-label">{{ stat.label }}</dt>
        <dd class="rs__value">{{ stat.value }}</dd>
        <dd class="rf-hint">{{ stat.hint }}</dd>
      </div>
    </dl>

    <div class="rf-card rf-scroll">
      <table class="rf-table">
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
          <tr v-for="row in paged" :key="row.id">
            <th scope="row">
              {{ row.name }}
              <span class="rf-kind">{{ kind(row) }}</span>
            </th>
            <template v-if="row.covered">
              <td>{{ percent(scores(row).precision) }}</td>
              <td>{{ percent(scores(row).recall) }}</td>
              <td><strong>{{ percent(scores(row).f1) }}</strong></td>
              <td>{{ row.right }}</td>
              <td>{{ row.extra }}</td>
              <td>{{ row.missed }}</td>
            </template>
            <td v-else colspan="6" class="rf-hint">Non couverte : aucune page vérifiée depuis son ajout.</td>
          </tr>
        </tbody>
      </table>
      <PaginationBar v-model:page-index="pageIndex" v-model:page-size="pageSize" :total="sorted.length" />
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
  grid-template-columns: repeat(auto-fit, minmax(12rem, 1fr));
  margin: 0;
}

.rs__stat {
  padding: 1.25rem 1.5rem;
}

.rs__stat + .rs__stat {
  border-left: 1px solid var(--rf-line);
}

.rs__stat dd {
  margin: 0;
  padding: 0;
}

.rs__value {
  font-size: 2.25rem;
  font-weight: 700;
  line-height: 1.3;
  letter-spacing: -0.02em;
}
</style>
