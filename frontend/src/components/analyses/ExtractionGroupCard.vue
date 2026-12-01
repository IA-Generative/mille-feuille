<script setup lang="ts">
import { computed, ref, useId } from "vue";

import EntityLocation from "@/components/analyses/EntityLocation.vue";
import ExtractionGroupFields from "@/components/analyses/ExtractionGroupFields.vue";
import ExtractionGroupPreview from "@/components/analyses/ExtractionGroupPreview.vue";
import type { EntityDefinition, EntityType, LabelDefinition } from "@/types/analyse";
import type { ExtractionGroup, FieldChange, GroupField } from "@/types/extractionGroup";

const props = defineProps<{
  group: ExtractionGroup;
  fields: GroupField[];
  available: EntityDefinition[];
  fieldNameError: (field: GroupField) => string;
  labels: LabelDefinition[];
  nameError: string;
  editing: boolean;
  readonly?: boolean;
  create: (name: string, type: EntityType) => { id: string } | { error: string };
}>();
const emit = defineEmits<{
  edit: [];
  done: [];
  remove: [];
  addEntity: [string];
  removeField: [GroupField];
  changeField: [string, FieldChange];
}>();

const cardinalityName = useId();
const confirming = ref(false);
const title = computed(() => props.group.name || "(sans nom)");
const many = computed(() => props.group.cardinality === "plusieurs");
const unidentified = computed(() => many.value && props.fields.length > 0 && !props.fields.some((field) => field.identifies));
const choices = [
  { value: "unique", label: "Un seul par document", hint: "Le requérant, la décision attaquée." },
  { value: "plusieurs", label: "Plusieurs par document", hint: "Chaque infraction, chaque pièce citée." },
] as const;
</script>

<template>
  <article class="group-card" :class="{ 'group-card--editing': editing }" :aria-label="`Groupe ${title}`">
    <header class="group-card__header">
      <div class="group-card__title">
        <span class="group-card__name">{{ title }}</span>
        <span class="fr-badge fr-badge--sm" :class="many ? 'fr-badge--purple-glycine' : 'fr-badge--blue-ecume'">
          <span aria-hidden="true" class="fr-mr-1v">{{ many ? "≡" : "•" }}</span>{{ many ? "plusieurs par document" : "un seul par document" }}
        </span>
      </div>
      <div v-if="!readonly" class="group-card__buttons">
        <DsfrButton v-if="!editing" :label="`Modifier le groupe « ${title} »`" icon-only tertiary no-outline icon="ri-edit-line" size="sm" @click="emit('edit')" />
        <DsfrButton :label="`Supprimer le groupe « ${title} »`" icon-only tertiary no-outline icon="ri-delete-bin-line" size="sm" @click="confirming = true" />
      </div>
    </header>

    <div v-if="confirming" class="group-card__confirm" role="alertdialog" :aria-label="`Supprimer le groupe ${title}`">
      <p class="fr-text--sm fr-mb-0">Supprimer ce groupe ? Ses entités reviennent dans la liste. Les champs créés ici sont perdus.</p>
      <DsfrButton label="Supprimer le groupe" size="sm" @click="emit('remove')" />
      <DsfrButton label="Annuler" secondary size="sm" @click="confirming = false" />
    </div>

    <p v-if="!editing" class="group-card__summary">
      {{ fields.length === 0 ? "Aucun champ." : fields.map((field) => field.name).join(" · ") }}
    </p>

    <div v-else class="group-card__form">
      <DsfrInput v-model="group.name" label="Nom du groupe" label-visible hint="Requérant, Infraction…" />
      <p v-if="nameError" class="fr-error-text fr-mt-0 fr-mb-0" role="alert">{{ nameError }}</p>

      <fieldset class="group-card__cardinality">
        <legend class="group-card__legend">Combien d'objets</legend>
        <label v-for="choice in choices" :key="choice.value" class="group-card__choice">
          <input v-model="group.cardinality" type="radio" :name="cardinalityName" :value="choice.value" />
          <span>{{ choice.label }}<span class="fr-hint-text">{{ choice.hint }}</span></span>
        </label>
      </fieldset>

      <DsfrInput
        v-model="group.instructions"
        label="Consigne du groupe"
        label-visible
        is-textarea
        rows="3"
        hint="Ce qui fait un objet. Exemple : « Une infraction par retrait de points. Ignorez celles citées en jurisprudence. »"
      />

      <ExtractionGroupFields
        :cardinality="group.cardinality"
        :fields="fields"
        :available="available"
        :name-error="fieldNameError"
        :create="create"
        @add="(id) => emit('addEntity', id)"
        @remove="(field) => emit('removeField', field)"
        @change="(id, change) => emit('changeField', id, change)"
      />
      <p v-if="unidentified" class="fr-info-text fr-mb-0">
        Aucun champ n'identifie l'objet : sur un long document, le même risque d'être compté deux fois.
      </p>

      <EntityLocation v-model:label-ids="group.labelIds" v-model:zones="group.zones" :labels="labels" subject="le groupe" />

      <ExtractionGroupPreview v-if="fields.length > 0" :name="group.name" :cardinality="group.cardinality" :fields="fields" />

      <div class="group-card__actions">
        <DsfrButton label="Terminer" secondary size="sm" @click="emit('done')" />
      </div>
    </div>
  </article>
</template>

<style scoped>
.group-card {
  border: 1px solid var(--border-default-grey);
  border-radius: 0.75rem;
  background: var(--background-default-grey);
}

.group-card--editing {
  box-shadow: var(--raised-shadow);
}

.group-card__header {
  display: flex;
  align-items: center;
  gap: 0.75rem;
  padding: 0.75rem 1rem 0.25rem;
}

.group-card__title {
  display: flex;
  align-items: center;
  flex-wrap: wrap;
  gap: 0.5rem;
  flex: 1;
}

.group-card__name {
  font-weight: 600;
}

.group-card__buttons {
  display: flex;
}

.group-card__confirm {
  display: flex;
  align-items: center;
  flex-wrap: wrap;
  gap: 0.75rem;
  padding: 0.5rem 1rem;
  background: var(--background-alt-grey);
}

.group-card__summary {
  margin: 0;
  padding: 0 1rem 0.75rem;
  font-size: 0.875rem;
  color: var(--text-mention-grey);
}

.group-card__form {
  display: flex;
  flex-direction: column;
  gap: 1rem;
  padding: 0.75rem 1rem 1rem;
}

.group-card__cardinality {
  display: flex;
  flex-wrap: wrap;
  gap: 0.5rem 2rem;
  margin: 0;
  padding: 0;
  border: none;
}

.group-card__legend {
  padding: 0;
  margin-bottom: 0.5rem;
  font-weight: 600;
}

.group-card__choice {
  display: flex;
  align-items: flex-start;
  gap: 0.5rem;
}

.group-card__choice input {
  margin-top: 0.4rem;
}

.group-card__actions {
  display: flex;
  justify-content: flex-end;
}
</style>
