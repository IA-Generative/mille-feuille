<script setup lang="ts">
// Deux versions côte à côte : ce qui a changé dans l'analyse, puis l'effet sur les résultats.
import { computed, ref, watch } from "vue";

import PaginationBar from "@/components/PaginationBar.vue";
import { commonTotals, compareRows, differs, type ComparedRow } from "@/components/quality/reference/compare";
import ReferenceDelta from "@/components/quality/reference/ReferenceDelta.vue";
import { percent, scores } from "@/components/quality/reference/scores";
import { useListView } from "@/composables/useListView";
import type { Measure } from "@/types/referenceSet";

const props = defineProps<{ before: Measure; after: Measure }>();

const rows = computed(() => compareRows(props.before.scores, props.after.scores));
const onlyDifferences = ref(false);
const shown = computed(() => (onlyDifferences.value ? rows.value.filter(differs) : rows.value));

const { pageIndex, pageSize, paged } = useListView(shown, (row) => row.name);
// Un autre filtre ou une autre comparaison repart de la première page.
watch([onlyDifferences, () => props.before], () => (pageIndex.value = 0));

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
    <dl class="rc__stats rf-card">
      <div v-for="stat in overall" :key="stat.label" class="rc__stat">
        <dt class="rf-label">{{ stat.label }}</dt>
        <dd class="rc__value">{{ percent(stat.after) }}</dd>
        <dd class="rc__from">
          <ReferenceDelta :points="stat.delta" />
          <span class="rf-hint">{{ before.analyseVersion }} : {{ percent(stat.before) }}</span>
        </dd>
      </div>
    </dl>
    <p class="rf-hint">
      Ensemble calculé sur les {{ common.count }} classes et entités mesurées dans les deux versions.
    </p>

    <div class="rc__changes">
      <span class="rf-label">Dans l'analyse, de {{ before.analyseVersion }} à {{ after.analyseVersion }}</span>
      <p v-if="!changes.length" class="rf-hint">Mêmes classes et mêmes entités.</p>
      <ul v-else>
        <li v-for="change in changes" :key="change">{{ change }}</li>
      </ul>
    </div>

    <div class="rf-card">
      <label class="rc__only">
        Seulement les différences
        <input v-model="onlyDifferences" type="checkbox" role="switch" class="rc__switch" />
      </label>
      <div class="rf-scroll">
        <table class="rf-table">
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
            <tr v-for="row in paged" :key="row.id" :class="{ 'rc__row--same': !differs(row) }">
              <th scope="row">
                {{ row.name }}
                <span class="rf-kind">
                  {{ row.kind === "classification" ? "classe" : "entité" }}
                  <span v-if="row.change !== 'same'" class="rc__tag">{{ CHANGES[row.change] }}</span>
                </span>
              </th>
              <td>{{ value(row, "before") }}</td>
              <td><strong>{{ value(row, "after") }}</strong></td>
              <td><ReferenceDelta :points="row.delta" /></td>
              <td v-for="key in ['right', 'extra', 'missed'] as const" :key="key" :class="{ rc__changed: counts(row, key).changed }">
                {{ counts(row, key).text }}
              </td>
            </tr>
          </tbody>
        </table>
      </div>
      <PaginationBar v-model:page-index="pageIndex" v-model:page-size="pageSize" :total="shown.length" />
    </div>
  </div>
</template>

<style scoped>
.rc {
  display: flex;
  flex-direction: column;
  gap: 1rem;
}

.rc__stats {
  display: grid;
  grid-template-columns: repeat(auto-fit, minmax(12rem, 1fr));
  margin: 0;
}

.rc__stat {
  padding: 1.25rem 1.5rem;
}

.rc__stat + .rc__stat {
  border-left: 1px solid var(--rf-line);
}

.rc__stat dd {
  margin: 0;
  padding: 0;
}

.rc__value {
  font-size: 2.25rem;
  font-weight: 700;
  line-height: 1.3;
  letter-spacing: -0.02em;
}

.rc__from {
  display: flex;
  flex-wrap: wrap;
  align-items: center;
  gap: 0.5rem;
}

.rc__changes ul {
  display: flex;
  flex-wrap: wrap;
  gap: 0.5rem;
  margin: 0.5rem 0 0;
  padding: 0;
  list-style: none;
}

.rc__changes li {
  padding: 0.25rem 0.75rem;
  border-radius: 999px;
  background: var(--background-alt-grey);
  font-size: 0.8125rem;
}

.rc__only {
  display: flex;
  align-items: center;
  justify-content: flex-end;
  gap: 0.625rem;
  padding: 0.75rem 1rem;
  font-size: 0.8125rem;
  cursor: pointer;
}

/* Interrupteur : la position du rond dit l'état, la couleur ne fait que l'accompagner. */
.rc__switch {
  position: relative;
  width: 2.25rem;
  height: 1.375rem;
  margin: 0;
  appearance: none;
  border-radius: 999px;
  background: var(--border-plain-grey);
  cursor: pointer;
}

.rc__switch::after {
  content: "";
  position: absolute;
  top: 0.1875rem;
  left: 0.1875rem;
  width: 1rem;
  height: 1rem;
  border-radius: 50%;
  background: var(--background-default-grey);
  transition: translate 0.15s;
}

.rc__switch:checked {
  background: var(--background-action-high-blue-france);
}

.rc__switch:checked::after {
  translate: 0.875rem;
}

@media (prefers-reduced-motion: reduce) {
  .rc__switch::after {
    transition: none;
  }
}

.rc__tag {
  display: inline-block;
  margin-left: 0.375rem;
  padding: 0 0.5rem;
  border-radius: 999px;
  background: var(--background-contrast-grey);
  color: var(--text-default-grey);
}

.rc__changed {
  font-weight: 700;
}

.rc__row--same {
  color: var(--text-mention-grey);
}
</style>
