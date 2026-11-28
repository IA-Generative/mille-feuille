<script setup lang="ts">
/** Par classe ou par entité : ce qui a été jugé, et ce que les instructeurs ont dû reprendre. */
import { computed } from "vue";

import type { DefinitionMetrics } from "@/types/quality";

const props = defineProps<{ rows: DefinitionMetrics[]; previous?: DefinitionMetrics[] | null }>();

const percent = (part: number, total: number) => (total ? `${Math.round((part / total) * 100)} %` : "—");
const correctRate = (row: DefinitionMetrics) => (row.judged ? row.correct / row.judged : null);
const before = (row: DefinitionMetrics) => props.previous?.find((p) => p.kind === row.kind && p.name === row.name) ?? null;
// Les plus reprises d'abord : là où l'analyse se trompe.
const sorted = computed(() =>
  [...props.rows].sort((a, b) => b.corrected + b.rejected + b.added - (a.corrected + a.rejected + a.added)),
);

function trend(row: DefinitionMetrics) {
  const old = before(row);
  const now = correctRate(row);
  const then = old ? correctRate(old) : null;
  if (now === null || then === null) return "";
  const diff = Math.round((now - then) * 100);
  return diff === 0 ? "=" : diff > 0 ? `+${diff} pts` : `${diff} pts`;
}
</script>

<template>
  <div class="fr-table fr-table--sm fr-mb-0">
    <table>
      <caption class="fr-sr-only">Résultats par classe et par entité</caption>
      <thead>
        <tr>
          <th scope="col">Classe ou entité</th>
          <th scope="col">Jugés</th>
          <th scope="col">Justes</th>
          <th v-if="previous" scope="col">Écart</th>
          <th scope="col">Corrigés</th>
          <th scope="col">Rejetés</th>
          <th scope="col">Ajoutés</th>
        </tr>
      </thead>
      <tbody>
        <tr v-for="row in sorted" :key="row.kind + row.name">
          <th scope="row">
            {{ row.name }}
            <span class="metrics__kind">{{ row.kind === "classification" ? "classe" : "entité" }}</span>
          </th>
          <td>{{ row.judged }} / {{ row.results }}</td>
          <td>{{ percent(row.correct, row.judged) }}</td>
          <td v-if="previous">{{ trend(row) }}</td>
          <td>{{ row.corrected }}</td>
          <td>{{ row.rejected }}</td>
          <td>{{ row.added }}</td>
        </tr>
      </tbody>
    </table>
  </div>
</template>

<style scoped>
.metrics__kind {
  display: block;
  color: var(--text-mention-grey);
  font-size: 0.75rem;
  font-weight: 400;
}
</style>
