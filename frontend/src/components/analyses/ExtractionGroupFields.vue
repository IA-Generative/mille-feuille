<script setup lang="ts">
import { ref, useId } from "vue";

import type { EntityDefinition, EntityType } from "@/types/analyse";
import type { GroupCardinality, GroupField } from "@/types/extractionGroup";

const props = defineProps<{
  cardinality: GroupCardinality;
  fields: GroupField[];
  /** Entités sémantiques qui ne sont dans aucun groupe. */
  available: EntityDefinition[];
  simpleCount: number;
  /** Crée un champ ; renvoie le message de refus, ou null. */
  create: (name: string, type: EntityType) => string | null;
}>();
const emit = defineEmits<{
  add: [string];
  remove: [GroupField];
  change: [string, { identifies?: boolean; multiple?: boolean }];
}>();

const types: EntityType[] = ["texte", "date", "nombre", "booléen", "identifiant"];
const addId = useId();
const newName = ref("");
const newType = ref<EntityType>("texte");
const error = ref("");

function pick(event: Event) {
  const select = event.target as HTMLSelectElement;
  if (select.value) emit("add", select.value);
  select.value = "";
}

function submit() {
  error.value = props.create(newName.value, newType.value) ?? "";
  if (!error.value) newName.value = "";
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
      <li v-for="field in fields" :key="field.id" class="group-fields__row">
        <span class="group-fields__name">
          {{ field.name }}
          <span class="fr-badge fr-badge--sm fr-badge--blue-ecume">{{ field.type }}</span>
        </span>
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
      </li>
    </ul>

    <div class="group-fields__add">
      <label class="fr-label" :for="addId">Ajouter une entité existante</label>
      <select :id="addId" class="fr-select" :disabled="available.length === 0" @change="pick">
        <option value="">{{ available.length === 0 ? "Aucune entité disponible" : "Choisir une entité…" }}</option>
        <option v-for="entity in available" :key="entity.id" :value="entity.id">{{ entity.name }}</option>
      </select>
      <p v-if="simpleCount > 0" class="fr-hint-text fr-mb-0">
        Les entités simples ne sont pas proposées : un groupe est extrait par l'IA.
      </p>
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

.group-fields__row {
  display: flex;
  align-items: center;
  flex-wrap: wrap;
  gap: 0.25rem 1rem;
  padding: 0.375rem 0.75rem;
  border-bottom: 1px solid var(--border-default-grey);
}

.group-fields__row:last-child {
  border-bottom: none;
}

.group-fields__name {
  flex: 1;
  min-width: 10rem;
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
