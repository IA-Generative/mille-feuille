<script setup lang="ts">
// Le tableau des objets d'un champ : lu, ou corrigé ligne par ligne. Les colonnes viennent du groupe.
import type { ObjectsValue } from "@/types/documentDraft";

const props = defineProps<{ value: ObjectsValue; label: string; editable?: boolean }>();
const emit = defineEmits<{ change: [ObjectsValue] }>();

const rows = (next: ObjectsValue["rows"]) => emit("change", { ...props.value, rows: next });
const set = (index: number, key: string, event: Event) =>
  rows(props.value.rows.map((row, i) => (i === index ? { ...row, [key]: (event.target as HTMLInputElement).value } : row)));
const add = () => rows([...props.value.rows, Object.fromEntries(props.value.columns.map((column) => [column.key, ""]))]);
const remove = (index: number) => rows(props.value.rows.filter((_, i) => i !== index));
</script>

<template>
  <div class="objects-table">
    <p v-if="value.rows.length === 0" class="fr-text--sm fr-mb-0">Aucun objet.</p>
    <div v-else class="objects-table__scroll" tabindex="0" role="region" :aria-label="label">
      <table>
        <caption class="fr-sr-only">{{ label }}</caption>
        <thead>
          <tr>
            <th v-for="column in value.columns" :key="column.key" scope="col">{{ column.label }}</th>
            <th v-if="editable" scope="col"><span class="fr-sr-only">Retirer</span></th>
          </tr>
        </thead>
        <tbody>
          <tr v-for="(row, index) in value.rows" :key="index">
            <td v-for="column in value.columns" :key="column.key">
              <input
                v-if="editable"
                class="fr-input"
                :value="row[column.key]"
                :aria-label="`${column.label}, ligne ${index + 1}`"
                @input="set(index, column.key, $event)"
              />
              <template v-else-if="row[column.key]">{{ row[column.key] }}</template>
              <span v-else class="objects-table__empty">vide</span>
            </td>
            <td v-if="editable">
              <DsfrButton :label="`Retirer la ligne ${index + 1}`" icon-only tertiary no-outline icon="ri-close-line" size="sm" @click="remove(index)" />
            </td>
          </tr>
        </tbody>
      </table>
    </div>
    <DsfrButton v-if="editable && !(value.single && value.rows.length > 0)" label="Ajouter une ligne" tertiary size="sm" @click="add" />
  </div>
</template>

<style scoped>
.objects-table {
  display: flex;
  flex-direction: column;
  align-items: flex-start;
  gap: 0.5rem;
}

.objects-table__scroll {
  max-width: 100%;
  overflow-x: auto;
}

.objects-table table {
  border-collapse: collapse;
  font-size: 0.875rem;
}

.objects-table th,
.objects-table td {
  padding: 0.25rem 0.5rem;
  text-align: left;
  border: 1px solid var(--border-default-grey);
}

.objects-table .fr-input {
  min-width: 9rem;
  margin: 0;
}

.objects-table__empty {
  font-style: italic;
  color: var(--text-mention-grey);
}
</style>
