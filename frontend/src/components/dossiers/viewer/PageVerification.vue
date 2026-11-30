<script setup lang="ts">
import type { MissingDefinition, StalePage } from "@/composables/useVerifiedPages";

// « Page vérifiée en entier » : ne se coche qu'une fois chaque résultat de la page décidé, sans quoi la mention dirait
// complète une page que personne n'a fini de relire.
const props = defineProps<{
  verified: boolean;
  /** Vérifiée avant que tout ce qu'il faut chercher aujourd'hui existe. */
  stale?: StalePage | null;
  /** Pages du document à revérifier. */
  toRedo?: number;
  /** Résultats de la page encore sans décision. */
  pending: number;
  /** Pages vérifiées du document, sur son total. */
  done: number;
  total: number;
  /** Pages du document qu'on peut marquer d'un coup (plus aucune décision en attente). */
  markable: number;
  busy: boolean;
}>();
const emit = defineEmits<{ toggle: [verified: boolean]; all: [] }>();
const toggle = (event: Event) => emit("toggle", (event.target as HTMLInputElement).checked);
const blocked = () => !props.verified && props.pending > 0;
const names = (items: MissingDefinition[], reason: MissingDefinition["reason"]) =>
  items
    .filter((item) => item.reason === reason)
    .map((item) => `${item.kind === "label" ? "classe" : "entité"} « ${item.name} »`)
    .join(", ");
</script>

<template>
  <div class="pv">
    <label class="pv__check">
      <input type="checkbox" :checked="verified" :disabled="busy || blocked()" @change="toggle" />
      Page vérifiée en entier
    </label>
    <span v-if="blocked()" class="pv__hint">{{ pending }} résultat(s) à décider d'abord</span>
    <span class="pv__hint">{{ done }}/{{ total }} page(s) vérifiée(s)</span>
    <span v-if="toRedo" class="pv__hint">{{ toRedo }} à revérifier</span>
    <button v-if="markable > 0" type="button" class="pv__button" :disabled="busy" @click="emit('all')">
      Marquer les {{ markable }} page(s) sans résultat en attente
    </button>
    <div v-if="stale" class="pv__stale" role="status">
      <strong>À revérifier.</strong>
      <span v-if="!stale.known">Marquée avant que l'on enregistre ce que couvre une vérification.</span>
      <span v-if="names(stale.toReview, 'added')">Ajouté depuis : {{ names(stale.toReview, "added") }}.</span>
      <span v-if="names(stale.toReview, 'changed')">Définition modifiée : {{ names(stale.toReview, "changed") }}.</span>
      <span>Cochez la case une fois la page relue pour cela.</span>
      <button type="button" class="pv__button" :disabled="busy" @click="emit('toggle', false)">Retirer la mention</button>
    </div>
  </div>
</template>

<style scoped>
.pv {
  display: flex;
  flex-wrap: wrap;
  align-items: center;
  gap: 0.75rem;
  margin-bottom: 0.5rem;
  font-size: 0.875rem;
}

.pv__check {
  display: flex;
  align-items: center;
  gap: 0.375rem;
}

.pv__hint {
  font-size: 0.8125rem;
  color: var(--text-mention-grey);
}

.pv__stale {
  display: flex;
  flex-basis: 100%;
  flex-wrap: wrap;
  align-items: center;
  gap: 0.375rem;
  padding: 0.5rem 0.75rem;
  font-size: 0.8125rem;
  border: 1px solid var(--border-plain-warning);
  border-radius: 0.5rem;
}

.pv__button {
  padding: 0.25rem 0.75rem;
  font-size: 0.8125rem;
  border: 1px solid var(--border-default-grey);
  border-radius: 999px;
}
</style>
