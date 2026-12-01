<script setup lang="ts">
/** Les objets des groupes d'extraction d'un document : une fiche pour un groupe unique, un tableau sinon. */
import { computed, ref, toRef } from "vue";

import ObjectEditor, { type Selection } from "@/components/dossiers/extraction/ObjectEditor.vue";
import PaginationBar from "@/components/PaginationBar.vue";
import { type ObjectTable, type ObjectValue, reviewNotes } from "@/composables/groupObjects";
import { type SaveObjects, useObjectCorrections } from "@/composables/useObjectCorrections";

/** `save` absent : la personne ne peut pas corriger (droit « valider » ou analyse figée). */
const props = defineProps<{ table: ObjectTable; save?: SaveObjects; pages?: number[] }>();
const emit = defineEmits<{ goto: [number] }>();

const corrections = useObjectCorrections(
  toRef(() => props.table),
  () => props.save,
);
const shown = corrections.table;
const notes = computed(() => reviewNotes(shown.value));
const editing = ref(false);
const selection = ref<Selection | null>(null);
const status = ref("");

const pageIndex = ref(0);
const pageSize = ref(10);
const rows = computed(() => shown.value.rows.slice(pageIndex.value * pageSize.value, (pageIndex.value + 1) * pageSize.value));
const fiche = computed(() => shown.value.single && shown.value.rows.length === 1);
const title = computed(() =>
  fiche.value ? shown.value.name : `${shown.value.name} (${shown.value.rows.length} objet${shown.value.rows.length > 1 ? "s" : ""})`,
);

/** En lecture, une valeur mène à sa page ; en correction, elle ouvre le panneau. */
function pick(number: number, field: string, value: ObjectValue | undefined, index: number) {
  if (editing.value) selection.value = { number, field, index };
  else if (value?.page) emit("goto", value.page);
}

function label(field: string, value: ObjectValue) {
  if (editing.value) return `Corriger ${field} : ${value.value}`;
  return value.page ? `${field} : ${value.value}, voir page ${value.page}` : `${field} : ${value.value}`;
}

async function done(change: () => Promise<unknown>) {
  const before = corrections.actions.value.length;
  await change();
  if (corrections.actions.value.length > before) status.value = `${corrections.actions.value.at(-1)}. Enregistré.`;
  selection.value = null;
}

function toggle() {
  editing.value = !editing.value;
  selection.value = null;
}

async function undo() {
  const label = corrections.actions.value.at(-1);
  const before = corrections.actions.value.length;
  await corrections.undo();
  if (corrections.actions.value.length < before) status.value = `Annulé : ${label}`;
  selection.value = null;
}

function add() {
  const number = corrections.addObject();
  status.value = `${shown.value.name} ${number} ajouté : saisissez une première valeur.`;
  pageIndex.value = Math.floor((shown.value.rows.length - 1) / pageSize.value);
  selection.value = { number, field: shown.value.fields[0], index: 0 };
}
</script>

<template>
  <section class="extraction-objects" :aria-label="`Groupe ${shown.name}`">
    <div class="extraction-objects__header">
      <h4 class="fr-text--md fr-text--bold fr-mb-0">{{ title }}</h4>
      <DsfrButton v-if="save" :label="editing ? 'Terminer' : 'Corriger'" :aria-pressed="editing" tertiary size="sm" @click="toggle" />
    </div>
    <p v-if="editing" class="fr-info-text fr-mb-0">
      Choisissez une valeur, une case vide ou un objet. Chaque geste est enregistré tout de suite.
    </p>
    <p class="fr-sr-only" role="status">{{ status }}</p>
    <DsfrAlert v-if="corrections.error.value" type="error" small :description="corrections.error.value" />
    <ul v-if="notes.length > 0" class="extraction-objects__notes" aria-label="À revoir">
      <li v-for="note in notes" :key="note">{{ note }}</li>
    </ul>

    <dl v-if="fiche" class="extraction-objects__card">
      <div v-for="(field, column) in shown.fields" :key="field" class="extraction-objects__line">
        <dt>{{ field }}</dt>
        <dd>
          <template v-if="shown.rows[0].cells[column].length === 0">
            <button v-if="editing" type="button" class="extraction-objects__empty" :aria-label="`Ajouter ${field}`" @click="pick(shown.rows[0].number, field, undefined, 0)">
              ajouter
            </button>
            <span v-else class="extraction-objects__empty">vide</span>
          </template>
          <template v-for="(value, index) in shown.rows[0].cells[column]" :key="value.value">
            <button type="button" class="extraction-objects__value" :aria-label="label(field, value)" @click="pick(shown.rows[0].number, field, value, index)">
              {{ value.value }} <span class="extraction-objects__page">{{ value.page ? `p. ${value.page}` : "à la main" }}</span>
            </button>
            <span v-if="value.review" class="fr-badge fr-badge--sm fr-badge--warning fr-badge--no-icon">à revoir</span>
            <span v-else-if="value.outOfScope" class="fr-badge fr-badge--sm fr-badge--warning fr-badge--no-icon">à vérifier</span>
          </template>
        </dd>
      </div>
    </dl>

    <template v-else>
      <div class="extraction-objects__scroll" tabindex="0" role="region" :aria-label="`Tableau ${shown.name}`">
        <table class="extraction-objects__table">
          <thead>
            <tr>
              <th scope="col">Objet</th>
              <th v-for="field in shown.fields" :key="field" scope="col">{{ field }}</th>
            </tr>
          </thead>
          <tbody>
            <tr v-for="row in rows" :key="row.number">
              <th scope="row">
                <button v-if="editing" type="button" :aria-label="`Corriger l'objet ${shown.name} ${row.number}`" @click="selection = { number: row.number }">
                  {{ shown.name }} {{ row.number }} <span aria-hidden="true">⋯</span>
                </button>
                <template v-else>{{ shown.name }} {{ row.number }}</template>
              </th>
              <td v-for="(values, column) in row.cells" :key="shown.fields[column]">
                <template v-if="values.length === 0">
                  <button v-if="editing" type="button" class="extraction-objects__empty" :aria-label="`Ajouter ${shown.fields[column]}, ${shown.name} ${row.number}`" @click="pick(row.number, shown.fields[column], undefined, 0)">
                    ajouter
                  </button>
                  <span v-else class="extraction-objects__empty">vide</span>
                </template>
                <div v-for="(value, index) in values" :key="value.value">
                  <button
                    type="button"
                    class="extraction-objects__value"
                    :aria-label="label(shown.fields[column], value)"
                    @click="pick(row.number, shown.fields[column], value, index)"
                  >
                    {{ value.value }} <span class="extraction-objects__page">{{ value.page ? `p. ${value.page}` : "à la main" }}</span>
                  </button>
                  <span v-if="value.review" class="fr-badge fr-badge--sm fr-badge--warning fr-badge--no-icon">à revoir</span>
            <span v-else-if="value.outOfScope" class="fr-badge fr-badge--sm fr-badge--warning fr-badge--no-icon">à vérifier</span>
                </div>
              </td>
            </tr>
          </tbody>
        </table>
      </div>
      <PaginationBar v-model:page-index="pageIndex" v-model:page-size="pageSize" :total="shown.rows.length" label="Objets par page" />
    </template>

    <ObjectEditor
      v-if="editing && selection"
      :table="shown"
      :selection="selection"
      :pages="pages"
      @value="(text, page) => done(() => corrections.setValue(selection!.number, selection!.field!, selection!.index ?? 0, text, page))"
      @move="(to) => done(() => corrections.moveValue(selection!.number, selection!.field!, selection!.index ?? 0, to))"
      @merge="(into) => done(() => corrections.mergeObjects(selection!.number, into))"
      @remove="done(() => corrections.removeObject(selection!.number))"
      @close="selection = null"
    />

    <div v-if="editing" class="extraction-objects__actions">
      <DsfrButton v-if="!shown.single" label="Ajouter un objet" tertiary icon="ri-add-line" size="sm" @click="add" />
      <DsfrButton label="Annuler le dernier geste" tertiary size="sm" :disabled="corrections.actions.value.length === 0 || corrections.busy.value" @click="undo" />
    </div>
    <ol v-if="editing && corrections.actions.value.length > 0" class="extraction-objects__history" aria-label="Gestes effectués">
      <li v-for="(action, index) in corrections.actions.value" :key="index">{{ action }}</li>
    </ol>
  </section>
</template>

<style scoped>
.extraction-objects {
  display: flex;
  flex-direction: column;
  gap: 0.5rem;
}

.extraction-objects__header {
  display: flex;
  align-items: center;
  justify-content: space-between;
}

.extraction-objects__actions {
  display: flex;
  flex-wrap: wrap;
  gap: 0.75rem;
}

.extraction-objects__history {
  margin: 0;
  font-size: 0.75rem;
  color: var(--text-mention-grey);
}

.extraction-objects__notes {
  margin: 0;
  font-size: 0.8125rem;
  color: var(--text-default-warning);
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
