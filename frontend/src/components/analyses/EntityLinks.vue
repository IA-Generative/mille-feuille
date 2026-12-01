<script setup lang="ts">
import { computed, ref, useId } from "vue";

import { linkEntities, linkedTo, unlinkEntities } from "@/composables/useEntityLinks";
import type { EntityDefinition } from "@/types/analyse";

const props = defineProps<{ entity: EntityDefinition; entities: EntityDefinition[] }>();

const selectId = useId();
const hintId = useId();
const status = ref("");

const linked = computed(() => linkedTo(props.entities, props.entity));
// Une entité sans nom ne se désigne pas : on ne la propose pas.
const available = computed(() =>
  props.entities.filter((other) => other.id !== props.entity.id && other.name && !props.entity.linkedIds?.includes(other.id)),
);
const hasSimple = computed(() => [props.entity, ...linked.value].some((item) => item.nature !== "sémantique"));

function add(event: Event) {
  const select = event.target as HTMLSelectElement;
  const other = props.entities.find((item) => item.id === select.value);
  select.value = "";
  if (!other) return;
  linkEntities(props.entities, props.entity.id, other.id);
  status.value = `Liée à « ${other.name} ».`;
}

function remove(other: EntityDefinition) {
  unlinkEntities(props.entities, props.entity.id, other.id);
  status.value = `Lien avec « ${other.name} » retiré.`;
}
</script>

<template>
  <div class="entity-links">
    <label class="fr-label" :for="selectId">
      Entités liées
      <span :id="hintId" class="fr-hint-text">Celles qu'on pourrait confondre avec elle.</span>
    </label>

    <ul v-if="linked.length > 0" class="entity-links__list">
      <li v-for="other in linked" :key="other.id">
        <button type="button" class="fr-tag fr-tag--sm fr-tag--dismiss" :aria-label="`Retirer le lien avec « ${other.name} »`" @click="remove(other)">
          {{ other.name }}
        </button>
      </li>
    </ul>

    <select v-if="available.length > 0" :id="selectId" class="fr-select entity-links__select" :aria-describedby="hintId" @change="add">
      <option value="">Lier à une autre entité…</option>
      <option v-for="other in available" :key="other.id" :value="other.id">{{ other.name }}</option>
    </select>

    <p v-if="linked.length > 0 && hasSimple" class="fr-info-text fr-mb-0">Le lien ne sert qu'aux entités sémantiques.</p>
    <p class="fr-hint-text fr-mb-0">Aperçu : les liens ne sont pas encore enregistrés ni utilisés à l'extraction.</p>
    <p class="fr-sr-only" role="status">{{ status }}</p>
  </div>
</template>

<style scoped>
.entity-links {
  display: flex;
  flex-direction: column;
  align-items: flex-start;
  gap: 0.5rem;
}

.entity-links__list {
  display: flex;
  flex-wrap: wrap;
  gap: 0.5rem;
  list-style: none;
  margin: 0;
  padding: 0;
}

.entity-links__select {
  max-width: 20rem;
  margin: 0;
}
</style>
