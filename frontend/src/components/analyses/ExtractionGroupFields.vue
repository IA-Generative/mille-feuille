<script setup lang="ts">
import { ref, useId } from "vue";

import EntityDefinitionTips from "@/components/analyses/EntityDefinitionTips.vue";
import type { EntityDefinition, EntityType } from "@/types/analyse";
import type { FieldChange, GroupCardinality } from "@/types/extractionGroup";

const props = defineProps<{
  cardinality: GroupCardinality;
  fields: EntityDefinition[];
  /** Entités qui ne sont dans aucun groupe. */
  available: EntityDefinition[];
  nameError: (field: EntityDefinition) => string;
  /** Crée un champ ; renvoie son identifiant, ou le message de refus. */
  create: (name: string, type: EntityType) => { id: string } | { error: string };
}>();
const emit = defineEmits<{
  add: [string];
  remove: [EntityDefinition];
  change: [string, FieldChange];
}>();

const types: EntityType[] = ["texte", "date", "nombre", "booléen", "identifiant"];
const addId = useId();
const newName = ref("");
const newType = ref<EntityType>("texte");
const error = ref("");
const openId = ref<string | null>(null);

function pick(event: Event) {
  const select = event.target as HTMLSelectElement;
  if (select.value) emit("add", select.value);
  select.value = "";
}

function submit() {
  const result = props.create(newName.value, newType.value);
  error.value = "error" in result ? result.error : "";
  // Un champ qui vient d'être créé s'ouvre : il reste à écrire sa définition.
  if ("id" in result) {
    newName.value = "";
    openId.value = result.id;
  }
}

const checked = (event: Event) => (event.target as HTMLInputElement).checked;
</script>

<template>
  <fieldset class="group-fields">
    <legend class="group-fields__legend">Champs</legend>
    <p v-if="cardinality === 'plusieurs'" class="fr-hint-text fr-mb-0">
      Cochez ce qui <strong>identifie</strong> un objet (par exemple la date et l'heure) : cela évite de compter deux fois le même
      sur un long document.
    </p>

    <p v-if="fields.length === 0" class="fr-text--sm fr-mb-0">Aucun champ pour l'instant.</p>
    <ul v-else class="group-fields__list">
      <li v-for="field in fields" :key="field.id" class="group-fields__item">
        <div class="group-fields__row">
          <button
            type="button"
            class="group-fields__name"
            :aria-expanded="openId === field.id"
            @click="openId = openId === field.id ? null : field.id"
          >
            <span aria-hidden="true">{{ openId === field.id ? "▾" : "▸" }}</span>
            {{ field.name || "(sans nom)" }}
            <span class="fr-badge fr-badge--sm fr-badge--blue-ecume">{{ field.type }}</span>
            <span v-if="!field.definition.trim()" class="group-fields__missing">sans définition</span>
          </button>
          <label v-if="cardinality === 'plusieurs'" class="group-fields__option">
            <input type="checkbox" :checked="field.identifies" @change="emit('change', field.id, { identifies: checked($event) })" />
            Identifie<span class="fr-sr-only"> l'objet : {{ field.name }}</span>
          </label>
          <label class="group-fields__option">
            <input type="checkbox" :checked="field.multiple" @change="emit('change', field.id, { multiple: checked($event) })" />
            Plusieurs valeurs<span class="fr-sr-only"> : {{ field.name }}</span>
          </label>
          <DsfrButton
            :label="`Sortir « ${field.name} » du groupe`"
            icon-only
            tertiary
            no-outline
            icon="ri-close-line"
            size="sm"
            @click="emit('remove', field)"
          />
        </div>
        <div v-if="openId === field.id" class="group-fields__detail">
          <div class="group-fields__identity">
            <DsfrInput :model-value="field.name" label="Nom du champ" label-visible @update:model-value="(name: unknown) => emit('change', field.id, { name: String(name) })" />
            <DsfrSelect :model-value="field.type" label="Type" :options="types" @update:model-value="(type: unknown) => emit('change', field.id, { type: type as EntityType })" />
          </div>
          <p v-if="nameError(field)" class="fr-error-text fr-mt-0 fr-mb-0" role="alert">{{ nameError(field) }}</p>
          <DsfrInput
            :model-value="field.definition"
            label="Définition"
            label-visible
            is-textarea
            rows="3"
            @update:model-value="(definition: unknown) => emit('change', field.id, { definition: String(definition) })"
          />
          <EntityDefinitionTips nature="sémantique" />
        </div>
      </li>
    </ul>

    <div class="group-fields__add">
      <label class="fr-label" :for="addId">Ajouter une entité existante</label>
      <select :id="addId" class="fr-select" :disabled="available.length === 0" @change="pick">
        <option value="">{{ available.length === 0 ? "Aucune entité disponible" : "Choisir une entité…" }}</option>
        <option v-for="entity in available" :key="entity.id" :value="entity.id">
          {{ entity.name }}{{ entity.nature === "sémantique" ? "" : " (simple)" }}
        </option>
      </select>
      <p class="fr-hint-text fr-mb-0">Une entité simple passe en sémantique en entrant dans un groupe, extrait par l'IA.</p>
    </div>

    <form class="group-fields__create" @submit.prevent="submit">
      <DsfrInput v-model="newName" label="Ou créer un champ" label-visible />
      <DsfrSelect v-model="newType" label="Type du champ" :options="types" />
      <DsfrButton label="Créer le champ" type="submit" secondary size="sm" />
      <p class="fr-error-text group-fields__error" role="alert" v-show="error">{{ error }}</p>
    </form>
  </fieldset>
</template>

<style scoped>
.group-fields {
  display: flex;
  flex-direction: column;
  gap: 0.75rem;
  margin: 0;
  padding: 0;
  border: none;
}

.group-fields__legend {
  padding: 0;
  font-weight: 600;
}

.group-fields__list {
  list-style: none;
  margin: 0;
  padding: 0;
  border: 1px solid var(--border-default-grey);
  border-radius: 0.5rem;
}

.group-fields__item {
  padding: 0;
  border-bottom: 1px solid var(--border-default-grey);
}

.group-fields__item:last-child {
  border-bottom: none;
}

.group-fields__row {
  display: flex;
  align-items: center;
  flex-wrap: wrap;
  gap: 0.25rem 1rem;
  padding: 0.375rem 0.75rem;
}

.group-fields__name {
  display: flex;
  align-items: center;
  flex-wrap: wrap;
  gap: 0.5rem;
  flex: 1;
  min-width: 10rem;
  padding: 0.25rem 0;
  text-align: left;
}

.group-fields__missing {
  font-size: 0.75rem;
  font-style: italic;
  color: var(--text-default-warning);
}

.group-fields__detail {
  display: flex;
  flex-direction: column;
  gap: 0.75rem;
  padding: 0.75rem;
  background: var(--background-alt-grey);
}

.group-fields__detail > * {
  margin: 0;
}

.group-fields__identity {
  display: flex;
  flex-wrap: wrap;
  align-items: flex-start;
  gap: 0.75rem;
}

.group-fields__identity > * {
  margin: 0;
}

.group-fields__option {
  display: flex;
  align-items: center;
  gap: 0.375rem;
  font-size: 0.875rem;
}

.group-fields__add select {
  max-width: 20rem;
}

.group-fields__create {
  display: flex;
  align-items: flex-end;
  flex-wrap: wrap;
  gap: 0.75rem;
}

.group-fields__create > * {
  margin: 0;
}

.group-fields__error {
  flex-basis: 100%;
}
</style>
