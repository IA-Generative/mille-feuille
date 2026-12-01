<script setup lang="ts">
import { computed, ref, watch } from "vue";

import type { ObjectChoice } from "@/composables/annotationObjects";

// Ajouter une valeur que le modèle a manquée : choisir l'entité, saisir la valeur (préremplie par le texte
// sélectionné), encadrer l'endroit sur l'image si on le souhaite.
const props = defineProps<{
  entities: { id: string; name: string }[];
  /** Pour les champs d'un groupe répété : les objets où ranger la valeur. */
  objects?: Record<string, ObjectChoice>;
  initialValue: string;
  fromText: boolean;
  hasZone: boolean;
  zoneAvailable: boolean;
  busy: boolean;
}>();
const emit = defineEmits<{ save: [definitionId: string, value: string, object?: number]; cancel: []; zone: [] }>();

const definitionId = ref(props.entities.length === 1 ? props.entities[0].id : "");
const value = ref(props.initialValue);
watch(
  () => props.initialValue,
  (next) => (value.value = next),
);
const choice = computed(() => props.objects?.[definitionId.value]);
const object = ref(0);
// Changer d'entité change de groupe : le choix repart de zéro. Sans objet existant, c'est forcément le premier.
watch(
  choice,
  (next) => (object.value = next && next.objects.length === 0 ? next.next : 0),
  { immediate: true },
);
const ready = computed(
  () => !!definitionId.value && !!value.value.trim() && !props.busy && (!choice.value || object.value > 0),
);
function save() {
  if (!ready.value) return;
  if (choice.value) emit("save", definitionId.value, value.value.trim(), object.value);
  else emit("save", definitionId.value, value.value.trim());
}
</script>

<template>
  <form class="av" aria-label="Ajouter une valeur" @submit.prevent="save">
    <label class="fr-sr-only" for="av-entity">Entité</label>
    <select id="av-entity" v-model="definitionId" class="fr-select">
      <option value="" disabled>Quelle entité ?</option>
      <option v-for="entity in entities" :key="entity.id" :value="entity.id">{{ entity.name }}</option>
    </select>
    <template v-if="choice">
      <label class="fr-sr-only" for="av-object">{{ choice.group }} concerné</label>
      <select id="av-object" v-model="object" class="fr-select">
        <option :value="0" disabled>Quel objet « {{ choice.group }} » ?</option>
        <option v-for="item in choice.objects" :key="item.number" :value="item.number">
          {{ choice.group }} {{ item.number }} — {{ item.summary }}
        </option>
        <option :value="choice.next">Nouvel objet ({{ choice.group }} {{ choice.next }})</option>
      </select>
      <p class="av__hint">Aperçu : l'objet choisi n'est pas encore enregistré.</p>
    </template>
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
