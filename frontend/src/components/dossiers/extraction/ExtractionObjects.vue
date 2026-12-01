<script setup lang="ts">
/** Les objets des groupes d'extraction d'un document : une fiche pour un groupe unique, un tableau sinon. */
import { computed, ref } from "vue";

import PaginationBar from "@/components/PaginationBar.vue";
import type { ObjectTable, ObjectValue } from "@/composables/groupObjects";

const props = defineProps<{ table: ObjectTable }>();
const emit = defineEmits<{ goto: [number] }>();

const pageIndex = ref(0);
const pageSize = ref(10);
const rows = computed(() => props.table.rows.slice(pageIndex.value * pageSize.value, (pageIndex.value + 1) * pageSize.value));
const fiche = computed(() => props.table.single && props.table.rows.length === 1);
const title = computed(() =>
  fiche.value ? props.table.name : `${props.table.name} (${props.table.rows.length} objet${props.table.rows.length > 1 ? "s" : ""})`,
);
const label = (field: string, value: ObjectValue) => `${field} : ${value.value}, voir page ${value.page}`;
</script>

<template>
  <section class="extraction-objects" :aria-label="`Groupe ${table.name}`">
    <h4 class="fr-text--md fr-text--bold fr-mb-0">{{ title }}</h4>

    <dl v-if="fiche" class="extraction-objects__card">
      <div v-for="(field, column) in table.fields" :key="field" class="extraction-objects__line">
        <dt>{{ field }}</dt>
        <dd>
          <span v-if="table.rows[0].cells[column].length === 0" class="extraction-objects__empty">vide</span>
          <template v-for="value in table.rows[0].cells[column]" :key="value.value">
            <button type="button" class="extraction-objects__value" :aria-label="label(field, value)" @click="emit('goto', value.page)">
              {{ value.value }} <span class="extraction-objects__page">p. {{ value.page }}</span>
            </button>
            <span v-if="value.outOfScope" class="fr-badge fr-badge--sm fr-badge--warning fr-badge--no-icon">à vérifier</span>
          </template>
        </dd>
      </div>
    </dl>

    <template v-else>
      <div class="extraction-objects__scroll" tabindex="0" role="region" :aria-label="`Tableau ${table.name}`">
        <table class="extraction-objects__table">
          <thead>
            <tr>
              <th scope="col">Objet</th>
              <th v-for="field in table.fields" :key="field" scope="col">{{ field }}</th>
            </tr>
          </thead>
          <tbody>
            <tr v-for="row in rows" :key="row.number">
              <th scope="row">{{ table.name }} {{ row.number }}</th>
              <td v-for="(values, column) in row.cells" :key="table.fields[column]">
                <span v-if="values.length === 0" class="extraction-objects__empty">vide</span>
                <div v-for="value in values" :key="value.value">
                  <button
                    type="button"
                    class="extraction-objects__value"
                    :aria-label="label(table.fields[column], value)"
                    @click="emit('goto', value.page)"
                  >
                    {{ value.value }} <span class="extraction-objects__page">p. {{ value.page }}</span>
                  </button>
                  <span v-if="value.outOfScope" class="fr-badge fr-badge--sm fr-badge--warning fr-badge--no-icon">à vérifier</span>
                </div>
              </td>
            </tr>
          </tbody>
        </table>
      </div>
      <PaginationBar v-model:page-index="pageIndex" v-model:page-size="pageSize" :total="table.rows.length" label="Objets par page" />
    </template>
  </section>
</template>

<style scoped>
.extraction-objects {
  display: flex;
  flex-direction: column;
  gap: 0.5rem;
}

.extraction-objects__card,
.extraction-objects__scroll {
  margin: 0;
  border: 1px solid var(--border-default-grey);
  border-radius: 0.5rem;
}

.extraction-objects__line {
  display: flex;
  flex-wrap: wrap;
  gap: 0.25rem 1rem;
  padding: 0.375rem 0.75rem;
  border-bottom: 1px solid var(--border-default-grey);
}

.extraction-objects__line:last-child {
  border-bottom: none;
}

.extraction-objects__line dt {
  min-width: 12rem;
  color: var(--text-mention-grey);
}

.extraction-objects__line dd {
  display: flex;
  flex-wrap: wrap;
  align-items: center;
  gap: 0.5rem;
  margin: 0;
  padding: 0;
}

.extraction-objects__scroll {
  overflow-x: auto;
}

.extraction-objects__table {
  width: 100%;
  border-collapse: collapse;
  font-size: 0.875rem;
}

.extraction-objects__table th,
.extraction-objects__table td {
  padding: 0.375rem 0.75rem;
  text-align: left;
  vertical-align: top;
  border-bottom: 1px solid var(--border-default-grey);
}

.extraction-objects__table tbody tr:last-child > * {
  border-bottom: none;
}

.extraction-objects__value {
  padding: 0;
  text-align: left;
}

.extraction-objects__page {
  font-size: 0.75rem;
  color: var(--text-mention-grey);
}

.extraction-objects__empty {
  font-style: italic;
  color: var(--text-mention-grey);
}
</style>
