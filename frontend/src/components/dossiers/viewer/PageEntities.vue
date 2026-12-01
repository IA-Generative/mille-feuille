<script setup lang="ts">
import { nextTick, ref, watch } from "vue";

import type { PageEntity } from "@/composables/viewerEntities";

// Les valeurs d'une page, numérotées comme leurs zones sur l'image. Survoler ou atteindre au clavier une valeur met sa
// zone en avant ; `selected` vient aussi d'un clic sur une zone.
const props = defineProps<{ entities: PageEntity[]; selected: number | null }>();
const emit = defineEmits<{ hover: [index: number | null]; select: [index: number | null] }>();

// Une zone cliquée sur l'image amène sa valeur à l'écran.
const list = ref<HTMLOListElement | null>(null);
watch(
  () => props.selected,
  async (index) => {
    if (index === null) return;
    await nextTick();
    list.value?.children[index]?.scrollIntoView?.({ block: "nearest" });
  },
  { immediate: true },
);

const percent = (value: number) => `${Math.round(value * 100)} %`;
</script>

<template>
  <p v-if="!entities.length" class="pe__none">Aucune valeur trouvée sur cette page.</p>
  <ol v-else ref="list" class="pe" aria-label="Valeurs de la page">
    <li v-for="(entity, index) in entities" :key="entity.id" :class="{ 'pe--rejected': entity.state === 'rejeté' }">
      <button
        type="button"
        class="pe__item"
        :class="{ 'pe__item--selected': selected === index }"
        :aria-pressed="selected === index"
        @mouseenter="emit('hover', index)"
        @mouseleave="emit('hover', null)"
        @focus="emit('hover', index)"
        @blur="emit('hover', null)"
        @click="emit('select', selected === index ? null : index)"
      >
        <span class="pe__number" aria-hidden="true">{{ index + 1 }}</span>
        <span class="pe__body">
          <span class="pe__name">{{ entity.name }}<template v-if="entity.object"> · {{ entity.object }}</template></span>
          <strong class="pe__value">{{ entity.value }}</strong>
          <span class="pe__details">
            {{ entity.origin }}<template v-if="entity.confidence !== undefined"> · {{ percent(entity.confidence) }}</template>
            <template v-if="!entity.boxes.length"> · non localisée</template>
            <template v-if="entity.zoneCorrected"> · zone redessinée</template>
          </span>
          <span v-if="entity.outOfScope" class="fr-badge fr-badge--sm fr-badge--warning fr-badge--no-icon">
            Hors de l'endroit demandé
          </span>
          <DsfrBadge v-if="entity.state !== 'modèle'" :label="entity.state" :type="entity.state === 'validé' ? 'success' : entity.state === 'rejeté' ? 'error' : 'info'" small />
        </span>
      </button>
      <slot v-if="selected === index" name="actions" :entity="entity" />
    </li>
  </ol>
</template>

<style scoped>
.pe {
  margin: 0;
  padding: 0;
  list-style: none;
}

.pe li {
  padding: 0;
}

.pe__item {
  display: flex;
  gap: 0.75rem;
  width: 100%;
  margin-bottom: 0.5rem;
  padding: 0.5rem;
  text-align: left;
  border: 1px solid var(--border-default-grey);
  border-radius: 0.5rem;
}

.pe__item--selected {
  border-color: var(--border-action-high-blue-france);
  box-shadow: inset 0 0 0 1px var(--border-action-high-blue-france);
}

.pe__number {
  flex: none;
  width: 1.5rem;
  height: 1.5rem;
  line-height: 1.5rem;
  text-align: center;
  font-size: 0.75rem;
  border-radius: 999px;
  color: var(--text-inverted-blue-france);
  background: var(--background-action-high-blue-france);
}

.pe__body {
  display: flex;
  flex-direction: column;
  align-items: flex-start;
  gap: 0.125rem;
}

.pe__name,
.pe__details,
.pe__none {
  margin: 0;
  font-size: 0.8125rem;
  color: var(--text-mention-grey);
}

.pe__value {
  overflow-wrap: anywhere;
}

.pe--rejected .pe__value {
  text-decoration: line-through;
  color: var(--text-mention-grey);
}
</style>
