<script setup lang="ts">
/** Le panneau de correction de ce qui est choisi dans le tableau : une valeur (ou une case vide), ou un objet entier. */
import { computed, nextTick, ref, useId, watch } from "vue";

import type { ObjectTable } from "@/composables/groupObjects";

export interface Selection {
  number: number;
  /** Absent : l'objet entier. */
  field?: string;
  index?: number;
}

/** `pages` : les pages du document, pour dire où est écrite une valeur ajoutée. */
const props = withDefaults(defineProps<{ table: ObjectTable; selection: Selection; pages?: number[] }>(), { pages: () => [] });
const emit = defineEmits<{
  value: [string, number?];
  move: [number | null];
  merge: [number];
  remove: [];
  close: [];
}>();

const valueId = useId();
const targetId = useId();
const draft = ref("");
const target = ref("");
const pageId = useId();
const page = ref(0);
const panel = ref<HTMLElement>();

const current = computed(() => {
  const { number, field, index = 0 } = props.selection;
  if (!field) return undefined;
  return props.table.rows.find((row) => row.number === number)?.cells[props.table.fields.indexOf(field)]?.[index];
});
const others = computed(() => props.table.rows.filter((row) => row.number !== props.selection.number));
const object = computed(() => (props.table.single ? props.table.name : `${props.table.name} ${props.selection.number}`));

watch(
  () => props.selection,
  () => {
    draft.value = current.value?.value ?? "";
    target.value = "";
    // Par défaut, la page des autres valeurs de l'objet : c'est le plus souvent là qu'il manque quelque chose.
    const row = props.table.rows.find((item) => item.number === props.selection.number);
    const known = row?.cells.flat().map((value) => value.page).filter(Boolean) ?? [];
    page.value = known.length ? Math.min(...known) : (props.pages[0] ?? 0);
    // Au clavier, on arrive directement dans le panneau : sur la valeur, ou sur la première action de l'objet.
    nextTick(() => panel.value?.querySelector<HTMLElement>("input, select, form button, .object-editor__remove button")?.focus());
  },
  { immediate: true },
);

function move() {
  if (target.value) emit("move", target.value === "new" ? null : Number(target.value));
}

function merge() {
  if (target.value) emit("merge", Number(target.value));
}
</script>

<template>
  <div ref="panel" class="object-editor" role="group" :aria-label="`Corriger ${selection.field ?? 'l\'objet'}, ${object}`">
    <div class="object-editor__header">
      <strong>{{ selection.field ? `${selection.field} · ${object}` : object }}</strong>
      <DsfrButton label="Fermer" tertiary no-outline size="sm" @click="emit('close')" />
    </div>

    <template v-if="selection.field">
      <form class="object-editor__line" @submit.prevent="emit('value', draft, current || !page ? undefined : page)">
        <label class="fr-label" :for="valueId">Valeur</label>
        <input :id="valueId" v-model="draft" class="fr-input" />
        <template v-if="!current && pages.length > 1">
          <label class="fr-label object-editor__page-label" :for="pageId">Écrite en page</label>
          <select :id="pageId" v-model="page" class="fr-select object-editor__page">
            <option v-for="number in pages" :key="number" :value="number">{{ number }}</option>
          </select>
        </template>
        <DsfrButton type="submit" label="Corriger" size="sm" />
        <DsfrButton v-if="current" label="Retirer" secondary size="sm" @click="emit('value', '')" />
      </form>
      <form v-if="current && !table.single" class="object-editor__line" @submit.prevent="move">
        <label class="fr-label" :for="targetId">Déplacer vers</label>
        <select :id="targetId" v-model="target" class="fr-select">
          <option value="">Choisir…</option>
          <option v-for="row in others" :key="row.number" :value="String(row.number)">{{ table.name }} {{ row.number }}</option>
          <option value="new">Un nouvel objet</option>
        </select>
        <DsfrButton type="submit" label="Déplacer" secondary size="sm" :disabled="!target" />
      </form>
    </template>

    <template v-else>
      <form v-if="others.length > 0" class="object-editor__line" @submit.prevent="merge">
        <label class="fr-label" :for="targetId">Fusionner dans</label>
        <select :id="targetId" v-model="target" class="fr-select">
          <option value="">Choisir…</option>
          <option v-for="row in others" :key="row.number" :value="String(row.number)">{{ table.name }} {{ row.number }}</option>
        </select>
        <DsfrButton type="submit" label="Fusionner" secondary size="sm" :disabled="!target" />
      </form>
      <div class="object-editor__remove">
        <DsfrButton label="Supprimer cet objet" secondary size="sm" @click="emit('remove')" />
      </div>
    </template>
  </div>
</template>

<style scoped>
.object-editor {
  display: flex;
  flex-direction: column;
  gap: 0.75rem;
  padding: 0.75rem 1rem;
  border: 1px solid var(--border-default-grey);
  border-radius: 0.5rem;
  background: var(--background-alt-grey);
}

.object-editor__header {
  display: flex;
  align-items: center;
  justify-content: space-between;
}

.object-editor__line {
  display: flex;
  flex-wrap: wrap;
  align-items: center;
  gap: 0.75rem;
}

.object-editor__line > * {
  margin: 0;
}

.object-editor__line .fr-label {
  min-width: 8rem;
}

.object-editor__line .object-editor__page-label {
  min-width: 0;
}

.object-editor__line .object-editor__page {
  width: 6rem;
}

.object-editor__line .fr-input,
.object-editor__line .fr-select {
  width: 18rem;
  max-width: 100%;
}
</style>
