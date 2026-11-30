<script setup lang="ts">
// Deux versions côte à côte : ce qui a changé dans l'analyse, puis l'effet sur les résultats.
import { computed, ref } from "vue";

import { commonTotals, compareRows, differs, type ComparedRow } from "@/components/quality/reference/compare";
import ReferenceDelta from "@/components/quality/reference/ReferenceDelta.vue";
import { percent, scores } from "@/components/quality/reference/scores";
import type { Measure } from "@/types/referenceSet";

const props = defineProps<{ before: Measure; after: Measure }>();

const rows = computed(() => compareRows(props.before.scores, props.after.scores));
const onlyDifferences = ref(false);
const shown = computed(() => (onlyDifferences.value ? rows.value.filter(differs) : rows.value));

const CHANGES = { added: "Ajoutée", removed: "Retirée", modified: "Définition modifiée" } as const;
const changes = computed(() =>
  rows.value
    .flatMap((r) => [
      ...(r.change === "same" ? [] : [`${CHANGES[r.change]} : ${r.name}`]),
      ...(r.formerName ? [`Renommée : ${r.formerName} → ${r.name}`] : []),
    ])
    .sort(),
);

const common = computed(() => commonTotals(rows.value));
const overall = computed(() => {
  const [old, now] = [scores(common.value.before), scores(common.value.after)];
  return (["precision", "recall", "f1"] as const).map((key) => ({
    label: { precision: "Précision", recall: "Rappel", f1: "F1" }[key],
    before: old[key],
    after: now[key],
    delta: old[key] === null || now[key] === null ? null : Math.round((now[key]! - old[key]!) * 100),
  }));
});

const value = (row: ComparedRow, side: "before" | "after") => {
  const score = row[side];
  if (!score) return "absente";
  return score.covered ? percent(scores(score).f1) : "non couverte";
};
const counts = (row: ComparedRow, key: "right" | "extra" | "missed") => {
  const [a, b] = [row.before, row.after].map((s) => (s?.covered ? String(s[key]) : "—"));
  return { text: a === b ? a : `${a} → ${b}`, changed: a !== b };
};
</script>

<template>
  <div class="rc">
    <div class="rc__changes">
      <p class="rc__title">Entre {{ before.analyseVersion }} et {{ after.analyseVersion }}, dans l'analyse</p>
      <p v-if="!changes.length" class="rc__hint">Mêmes classes et mêmes entités.</p>
      <ul v-else>
        <li v-for="change in changes" :key="change">{{ change }}</li>
      </ul>
    </div>

    <div class="rc__stats">
      <div v-for="stat in overall" :key="stat.label" class="rc__stat">
        <span class="rc__hint">{{ stat.label }}</span>
        <span class="rc__value">{{ percent(stat.before) }} → <strong>{{ percent(stat.after) }}</strong></span>
        <ReferenceDelta :points="stat.delta" />
      </div>
    </div>
    <p class="rc__hint">
      Ensemble calculé sur les {{ common.count }} classes et entités mesurées dans les deux versions.
    </p>

    <label class="rc__only">
      <input v-model="onlyDifferences" type="checkbox" />
      Seulement les différences
    </label>
    <div class="fr-table fr-table--sm fr-mb-0">
      <table>
        <caption class="fr-sr-only">Différences par classe et par entité</caption>
        <thead>
          <tr>
            <th scope="col">Classe ou entité</th>
            <th scope="col">F1 {{ before.analyseVersion }}</th>
            <th scope="col">F1 {{ after.analyseVersion }}</th>
            <th scope="col">Écart</th>
            <th scope="col">Justes</th>
            <th scope="col">En trop</th>
            <th scope="col">Manqués</th>
          </tr>
        </thead>
        <tbody>
          <tr v-for="row in shown" :key="row.id" :class="{ 'rc__row--same': !differs(row) }">
            <th scope="row">
              {{ row.name }}
              <span class="rc__kind">{{ row.kind === "classification" ? "classe" : "entité" }}</span>
              <span v-if="row.change !== 'same'" class="rc__tag">{{ CHANGES[row.change] }}</span>
            </th>
            <td>{{ value(row, "before") }}</td>
            <td>{{ value(row, "after") }}</td>
            <td><ReferenceDelta :points="row.delta" /></td>
            <td v-for="key in ['right', 'extra', 'missed'] as const" :key="key" :class="{ rc__changed: counts(row, key).changed }">
              {{ counts(row, key).text }}
            </td>
          </tr>
        </tbody>
      </table>
    </div>
  </div>
</template>

<style scoped>
.rc {
  display: flex;
  flex-direction: column;
  gap: 0.75rem;
}

.rc__changes {
  padding: 0.75rem 1rem;
  border: 1px solid var(--border-default-grey);
  border-radius: 0.75rem;
  font-size: 0.875rem;
}

.rc__changes ul,
.rc__changes p {
  margin: 0;
}

.rc__title {
  font-weight: 700;
}

.rc__stats {
  display: grid;
  grid-template-columns: repeat(auto-fill, minmax(12rem, 1fr));
  gap: 0.75rem;
}

.rc__stat {
  display: flex;
  flex-direction: column;
  align-items: flex-start;
  gap: 0.25rem;
  padding: 0.75rem 1rem;
  border: 1px solid var(--border-default-grey);
  border-radius: 0.75rem;
}

.rc__value {
  font-size: 1.25rem;
}

.rc__hint {
  margin: 0;
  font-size: 0.8125rem;
  color: var(--text-mention-grey);
}

.rc__only {
  display: flex;
  align-items: center;
  gap: 0.375rem;
  font-size: 0.875rem;
}

.rc__kind {
  display: block;
  font-size: 0.75rem;
  font-weight: 400;
  color: var(--text-mention-grey);
}

.rc__tag {
  display: inline-block;
  padding: 0 0.5rem;
  border: 1px solid var(--border-plain-grey);
  border-radius: 999px;
  font-size: 0.75rem;
  font-weight: 400;
}

.rc__changed {
  font-weight: 700;
}

.rc__row--same {
  color: var(--text-mention-grey);
}
</style>
