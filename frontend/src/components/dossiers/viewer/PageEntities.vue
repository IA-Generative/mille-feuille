<script setup lang="ts">
import { computed, nextTick, ref, watch } from "vue";

import type { PageEntity } from "@/composables/viewerEntities";

// Les valeurs d'une page, numérotées comme leurs zones sur l'image. Survoler ou atteindre au clavier une valeur met sa
// zone en avant ; `selected` vient aussi d'un clic sur une zone.
const props = defineProps<{ entities: PageEntity[]; selected: number | null; canValidate?: boolean; busy?: boolean }>();
const emit = defineEmits<{
  /** Une valeur, ou toutes celles d'un objet. */
  hover: [index: number | number[] | null];
  select: [index: number | null];
  validate: [indexes: number[]];
}>();

// Les valeurs arrivent rangées : hors groupe, puis objet par objet. L'indice reste celui de la liste entière.
const sections = computed(() => {
  const found: { title: string; items: { entity: PageEntity; index: number }[] }[] = [];
  props.entities.forEach((entity, index) => {
    const title = entity.object ?? "";
    if (found.at(-1)?.title !== title) found.push({ title, items: [] });
    found.at(-1)!.items.push({ entity, index });
  });
  return found;
});
const grouped = computed(() => sections.value.some((section) => section.title));
const indexes = (section: (typeof sections.value)[number]) => section.items.map((item) => item.index);
// Ce que personne n'a encore jugé, et qui peut l'être d'ici.
const pending = (section: (typeof sections.value)[number]) =>
  section.items.filter(({ entity }) => entity.state === "modèle" && entity.predictionId).map((item) => item.index);

// Une zone cliquée sur l'image amène sa valeur à l'écran.
const list = ref<HTMLElement | null>(null);
watch(
  () => props.selected,
  async (index) => {
    if (index === null) return;
    await nextTick();
    list.value?.querySelector(`[data-index="${index}"]`)?.scrollIntoView?.({ block: "nearest" });
  },
  { immediate: true },
);

const percent = (value: number) => `${Math.round(value * 100)} %`;
</script>

<template>
  <p v-if="!entities.length" class="pe__none">Aucune valeur trouvée sur cette page.</p>
  <div v-else ref="list" class="pe-sections">
    <section v-for="(section, position) in sections" :key="section.title || position" :aria-label="section.title || 'Valeurs hors objet'">
      <div
        v-if="grouped"
        class="pe__header"
        @mouseenter="section.title && emit('hover', indexes(section))"
        @mouseleave="emit('hover', null)"
      >
        <h4 class="pe__title">{{ section.title || "Hors objet" }}</h4>
        <button
          v-if="section.title && canValidate && pending(section).length > 0"
          type="button"
          class="pe__validate"
          :disabled="busy"
          @focus="emit('hover', indexes(section))"
          @blur="emit('hover', null)"
          @click="emit('validate', pending(section))"
        >
          Valider {{ pending(section).length }} valeur{{ pending(section).length > 1 ? "s" : "" }}
          <span class="fr-sr-only">de {{ section.title }} sur cette page</span>
        </button>
      </div>
      <ol class="pe" :aria-label="section.title ? `Valeurs de ${section.title}` : 'Valeurs de la page'">
        <li
          v-for="{ entity, index } in section.items"
          :key="entity.id"
          :data-index="index"
          :class="{ 'pe--rejected': entity.state === 'rejeté' }"
        >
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
          <span class="pe__name">{{ entity.name }}</span>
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
    </section>
  </div>
</template>

<style scoped>
.pe__header {
  display: flex;
  align-items: center;
  justify-content: space-between;
  gap: 0.5rem;
  margin: 0.25rem 0 0.5rem;
}

.pe__title {
  margin: 0;
  font-size: 0.875rem;
}

.pe__validate {
  padding: 0.25rem 0.75rem;
  font-size: 0.8125rem;
  border: 1px solid var(--border-default-grey);
  border-radius: 999px;
}

.pe__validate:disabled {
  opacity: 0.5;
}

.pe {
  margin: 0;
  padding: 0;
  list-style: none;
  /* Le DSFR numérote les listes par `::marker` : les valeurs ont déjà leur numéro, celui de leur zone. */
  --ol-content: none;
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
