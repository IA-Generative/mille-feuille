<script setup lang="ts">
import { nextTick, ref, watch } from "vue";

import CollapsibleText from "@/components/analyses/CollapsibleText.vue";
import LabelExamples from "@/components/analyses/LabelExamples.vue";
import LlmAssistButton from "@/components/analyses/LlmAssistButton.vue";
import PaginationBar from "@/components/PaginationBar.vue";
import VersionHistory from "@/components/analyses/VersionHistory.vue";
import EditorIntro from "@/components/analyses/EditorIntro.vue";
import ErrorList from "@/components/ErrorList.vue";
import { useListView } from "@/composables/useListView";
import { useLabelExamples } from "@/composables/useLabelExamples";
import { suggestLabelDefinition, suggestLabels } from "@/composables/useLlmAssist";
import type { LabelDefinition, Version } from "@/types/analyse";

const props = defineProps<{
  analyseId: string;
  labels: LabelDefinition[];
  versions: Version<LabelDefinition[]>[];
  /** Lecture seule : le rôle de la personne ne permet pas de modifier les labels. */
  readonly?: boolean;
}>();
const emit = defineEmits<{ save: [LabelDefinition[]]; restore: [string] }>();

const draftLabels = ref<LabelDefinition[]>(cloneLabels(props.labels));
const isDirty = ref(false);
const editingId = ref<string | null>(null);
const { query, pageIndex, pageSize, hasSearch, filtered, paged, reveal } = useListView(draftLabels, (item) => `${item.name} ${item.definition}`);
const isSuggestingList = ref(false);
const suggestingDefinitionId = ref<string | null>(null);
const { countOf } = useLabelExamples();
const statusMessage = ref("");
const aiErrors = ref<string[]>([]);

// On vide puis on remplit au tick suivant : un message identique au précédent est ainsi annoncé de nouveau.
function announce(message: string) {
  statusMessage.value = "";
  nextTick(() => (statusMessage.value = message));
}

function cloneLabels(labels: LabelDefinition[]): LabelDefinition[] {
  return labels.map((label) => ({ ...label }));
}

watch(
  () => props.labels,
  (labels) => {
    draftLabels.value = cloneLabels(labels);
    isDirty.value = false;
    editingId.value = null;
  },
);

watch(
  draftLabels,
  (labels) => {
    isDirty.value = JSON.stringify(labels) !== JSON.stringify(props.labels);
  },
  { deep: true },
);

function addLabel() {
  draftLabels.value.push({ id: `label-${Date.now()}`, name: "", definition: "" });
  editingId.value = draftLabels.value[draftLabels.value.length - 1].id;
  reveal(editingId.value);
  announce("Label ajouté.");
}

function removeLabel(id: string) {
  const name = draftLabels.value.find((label) => label.id === id)?.name || "sans nom";
  draftLabels.value = draftLabels.value.filter((label) => label.id !== id);
  if (editingId.value === id) editingId.value = null;
  announce(`Label « ${name} » supprimé.`);
}

async function applySuggestions(model: string | null) {
  isSuggestingList.value = true;
  const aiErrors = ref<string[]>([]);
  announce("Génération en cours…");
  try {
    const suggestions = await suggestLabels(model);
    draftLabels.value = suggestions.map((label, index) => ({ ...label, id: `label-suggestion-${index}` }));
    editingId.value = null;
    announce("Liste proposée : vérifiez-la, puis enregistrez.");
  } catch (error) {
    statusMessage.value = "";
    aiErrors.value = [error instanceof Error ? error.message : "Échec de l'aide IA."];
  } finally {
    isSuggestingList.value = false;
  }
}

async function applyDefinitionSuggestion(label: LabelDefinition, model: string | null) {
  suggestingDefinitionId.value = label.id;
  aiErrors.value = [];
  try {
    label.definition = await suggestLabelDefinition(label.name, model);
  } catch (error) {
    aiErrors.value = [error instanceof Error ? error.message : "Échec de l'aide IA."];
  } finally {
    suggestingDefinitionId.value = null;
  }
}

function save() {
  emit("save", draftLabels.value);
  announce("Labels enregistrés.");
}

function formatVersionContent(labels: LabelDefinition[]) {
  return labels.length > 0 ? labels.map((label) => label.name || "(sans nom)").join(", ") : "(aucun label)";
}
</script>

<template>
  <div class="labels-editor">
    <h4 class="fr-h6 labels-editor__title">Labels de classification</h4>
    <p class="fr-sr-only" role="status">{{ statusMessage }}</p>
    <EditorIntro v-if="$slots.description"><slot name="description" /></EditorIntro>

    <DsfrInput
      v-if="hasSearch"
      v-model="query"
      label="Rechercher"
      label-visible
      hint="Par nom ou définition"
      class="labels-editor__search"
    />
        <p v-if="draftLabels.length === 0" class="fr-text--sm">Aucun label défini.</p>
    <p v-else-if="filtered.length === 0" class="fr-text--sm">Aucun résultat pour « {{ query }} ».</p>

    <ul v-else class="labels-editor__list">
      <li
        v-for="item in paged"
        :key="item.id"
        class="labels-editor__item"
        :class="{ 'labels-editor__item--editing': editingId === item.id }"
      >
        <div v-if="editingId !== item.id" class="labels-editor__summary">
          <div class="labels-editor__text">
            <div class="labels-editor__name">
              <DsfrTag :label="item.name || '(sans nom)'" class="labels-editor__tag" />
              <span v-if="countOf(item.id) > 0" class="fr-badge fr-badge--sm fr-badge--info fr-badge--no-icon">
                {{ countOf(item.id) }} exemple{{ countOf(item.id) > 1 ? "s" : "" }}
              </span>
            </div>
            <CollapsibleText v-if="item.definition" :text="item.definition" />
          </div>
          <div v-if="!readonly" class="labels-editor__buttons">
            <DsfrButton :label="`Modifier le label « ${item.name || 'sans nom'} »`" icon-only tertiary no-outline icon="ri-edit-line" size="sm" @click="editingId = item.id" />
            <DsfrButton
              :label="`Supprimer le label « ${item.name || 'sans nom'} »`"
              icon-only
              tertiary
              no-outline
              icon="ri-delete-bin-line"
              size="sm"
              @click="removeLabel(item.id)"
            />
          </div>
        </div>

        <div v-else class="labels-editor__form">
          <div class="labels-editor__fields">
            <DsfrInput v-model="item.name" label="Label" label-visible />
            
          </div>
          <DsfrInput v-model="item.definition" label="Définition" label-visible is-textarea rows="3" />
          <LabelExamples :analyse-id="analyseId" :label-id="item.id" :saved="labels.some((label) => label.id === item.id)" />
          <div class="labels-editor__form-actions">
            <LlmAssistButton
              compact
              label="Suggérer une définition"
              :loading="suggestingDefinitionId === item.id"
              @click="(model) => applyDefinitionSuggestion(item, model)"
            />
            <DsfrButton label="Terminer" secondary size="sm" class="fr-ml-auto" @click="editingId = null" />
          </div>
        </div>
      </li>
    </ul>

    <PaginationBar v-model:page-index="pageIndex" v-model:page-size="pageSize" :total="filtered.length" label="Par page" />

    <ErrorList :errors="aiErrors" />

    <div v-if="!readonly" class="labels-editor__actions">
      <DsfrButton label="Ajouter un label" tertiary icon="ri-add-line" size="sm" @click="addLabel" />
      <LlmAssistButton label="Suggérer des labels" :loading="isSuggestingList" @click="applySuggestions" />
      <DsfrButton label="Enregistrer" :disabled="!isDirty" size="sm" @click="save" />
    </div>

        <p v-if="readonly" class="fr-hint-text fr-mb-0">
      Votre rôle ne permet pas de modifier les labels.
    </p>
    <p v-else-if="!isDirty" class="fr-hint-text fr-mb-0">Aucune modification à enregistrer.</p>

    <VersionHistory :versions="versions" :format-content="formatVersionContent" :readonly="readonly" @restore="emit('restore', $event)" />
  </div>
</template>

<style scoped>
.labels-editor {
  display: flex;
  flex-direction: column;
  gap: 1rem;
}

.labels-editor__title {
  margin: 0;
}

.labels-editor__list {
  list-style: none;
  margin: 0;
  padding: 0;
  display: flex;
  flex-direction: column;
  gap: 0.5rem;
}

.labels-editor__item {
  border: 1px solid var(--border-default-grey);
  border-left: 3px solid var(--border-action-high-blue-france);
  border-radius: 0.5rem;
  background: var(--background-default-grey);
}

.labels-editor__item--editing {
  border-color: var(--border-action-high-blue-france);
  box-shadow: var(--raised-shadow);
}

.labels-editor__summary {
  display: flex;
  align-items: flex-start;
  gap: 0.75rem;
  padding: 0.75rem 1rem;
}

.labels-editor__text {
  flex: 1;
  min-width: 0;
}

.labels-editor__name {
  display: flex;
  align-items: center;
  flex-wrap: wrap;
  gap: 0.5rem;
  margin: 0;
}

/* Le tag a son propre gabarit ; un nom très long doit pouvoir passer à la ligne. */
.labels-editor__tag {
  overflow-wrap: anywhere;
}

.labels-editor__buttons {
  display: flex;
  flex-shrink: 0;
}

.labels-editor__form {
  display: flex;
  flex-direction: column;
  gap: 0.75rem;
  padding: 1rem;
}

.labels-editor__fields {
  display: flex;
  align-items: flex-start;
  gap: 0.75rem;
  flex-wrap: wrap;
}

.labels-editor__fields > :first-child {
  flex: 1;
  min-width: 12rem;
}

.labels-editor__form-actions {
  display: flex;
  align-items: center;
  gap: 0.5rem;
  flex-wrap: wrap;
}

.labels-editor__actions {
  display: flex;
  gap: 0.75rem;
  flex-wrap: wrap;
}
</style>
