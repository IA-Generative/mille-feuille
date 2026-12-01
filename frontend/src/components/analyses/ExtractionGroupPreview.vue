<script setup lang="ts">
import { computed } from "vue";

import { previewRows } from "@/composables/groupPreview";
import type { EntityDefinition } from "@/types/analyse";
import type { GroupCardinality } from "@/types/extractionGroup";

const props = defineProps<{ name: string; cardinality: GroupCardinality; fields: EntityDefinition[] }>();
const title = computed(() => props.name || "Objet");
const rows = computed(() => previewRows(props.cardinality, props.fields));
</script>

<template>
  <figure class="group-preview">
    <figcaption class="fr-text--sm fr-text--bold fr-mb-1v">Ce que rendrait l'extraction (valeurs inventées)</figcaption>
    <div class="group-preview__scroll" tabindex="0" role="region" :aria-label="`Aperçu du groupe ${title}`">
      <table class="group-preview__table">
        <thead>
          <tr>
            <th scope="col">Objet</th>
            <th v-for="field in fields" :key="field.id" scope="col">{{ field.name }}</th>
          </tr>
        </thead>
        <tbody>
          <tr v-for="(row, index) in rows" :key="index">
            <th scope="row">{{ cardinality === "unique" ? title : `${title} ${index + 1}` }}</th>
            <td v-for="(value, column) in row" :key="column">
              <template v-if="value">{{ value }}</template>
              <span v-else class="group-preview__empty">vide</span>
            </td>
          </tr>
        </tbody>
      </table>
    </div>
  </figure>
</template>

<style scoped>
.group-preview {
  margin: 0;
}

.group-preview__scroll {
  overflow-x: auto;
  border: 1px solid var(--border-default-grey);
  border-radius: 0.5rem;
}

.group-preview__table {
  width: 100%;
  border-collapse: collapse;
  font-size: 0.875rem;
}

.group-preview__table th,
.group-preview__table td {
  padding: 0.375rem 0.75rem;
  text-align: left;
  white-space: nowrap;
  border-bottom: 1px solid var(--border-default-grey);
}

.group-preview__table tbody tr:last-child > * {
  border-bottom: none;
}

.group-preview__empty {
  color: var(--text-mention-grey);
  font-style: italic;
}
</style>
