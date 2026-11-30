<script setup lang="ts">
import { computed, ref, watch } from "vue";

// Ajouter une valeur que le modèle a manquée : choisir l'entité, saisir la valeur (préremplie par le texte
// sélectionné), encadrer l'endroit sur l'image si on le souhaite.
const props = defineProps<{
  entities: { id: string; name: string }[];
  initialValue: string;
  fromText: boolean;
  hasZone: boolean;
  zoneAvailable: boolean;
  busy: boolean;
}>();
const emit = defineEmits<{ save: [definitionId: string, value: string]; cancel: []; zone: [] }>();

const definitionId = ref(props.entities.length === 1 ? props.entities[0].id : "");
const value = ref(props.initialValue);
watch(
  () => props.initialValue,
  (next) => (value.value = next),
);
const ready = computed(() => !!definitionId.value && !!value.value.trim() && !props.busy);
const save = () => ready.value && emit("save", definitionId.value, value.value.trim());
</script>

<template>
  <form class="av" aria-label="Ajouter une valeur" @submit.prevent="save">
    <label class="fr-sr-only" for="av-entity">Entité</label>
    <select id="av-entity" v-model="definitionId" class="fr-select">
      <option value="" disabled>Quelle entité ?</option>
      <option v-for="entity in entities" :key="entity.id" :value="entity.id">{{ entity.name }}</option>
    </select>
    <label class="fr-sr-only" for="av-value">Valeur</label>
    <input id="av-value" v-model="value" class="fr-input" type="text" placeholder="Valeur" />
    <p class="av__hint">
      <template v-if="fromText">Rattachée au texte sélectionné. </template>
      <template v-if="hasZone">Zone tracée sur l'image.</template>
    </p>
    <div class="av__row">
      <button type="submit" class="av__button av__button--primary" :disabled="!ready">Ajouter</button>
      <button v-if="zoneAvailable" type="button" class="av__button" @click="emit('zone')">{{ hasZone ? "Retracer la zone" : "Tracer la zone" }}</button>
      <button type="button" class="av__button" @click="emit('cancel')">Annuler</button>
    </div>
  </form>
</template>

<style scoped>
.av {
  display: flex;
  flex-direction: column;
  gap: 0.375rem;
  margin-bottom: 0.75rem;
  padding: 0.75rem;
  border: 1px solid var(--border-action-high-blue-france);
  border-radius: 0.5rem;
}

.av .fr-select,
.av .fr-input {
  margin: 0;
}

.av__hint {
  margin: 0;
  font-size: 0.8125rem;
  color: var(--text-mention-grey);
}

.av__row {
  display: flex;
  flex-wrap: wrap;
  gap: 0.375rem;
}

.av__button {
  padding: 0.25rem 0.75rem;
  font-size: 0.8125rem;
  border: 1px solid var(--border-default-grey);
  border-radius: 999px;
}

.av__button--primary {
  color: var(--text-inverted-blue-france);
  background: var(--background-action-high-blue-france);
}

.av__button:disabled {
  opacity: 0.5;
}
</style>
