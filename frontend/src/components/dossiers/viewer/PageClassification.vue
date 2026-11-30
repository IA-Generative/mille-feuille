<script setup lang="ts">
import type { PageLabel } from "@/composables/usePageClassifications";

// La classification d'une page : un libellé par label retenu, avec la méthode, la confiance et l'avis d'une personne.
defineProps<{ labels: PageLabel[]; selected?: string | null }>();
const emit = defineEmits<{ select: [id: string | null] }>();

const percent = (value: number) => `${Math.round(value * 100)} %`;
const details = (l: PageLabel) =>
  [l.manual && "ajouté à la main", l.method && `par ${l.method === "image" ? "l'image" : "le texte"}`, l.confidence !== undefined && percent(l.confidence)]
    .filter(Boolean)
    .join(" · ");
</script>

<template>
  <ul v-if="labels.length" class="pc" aria-label="Classification de la page">
    <li v-for="item in labels" :key="item.id">
      <button
        type="button"
        class="pc__item"
        :class="{ 'pc__item--selected': selected === item.id, 'pc__item--rejected': item.state === 'rejeté' }"
        :aria-pressed="selected === item.id"
        @click="emit('select', selected === item.id ? null : item.id)"
      >
        <strong>{{ item.label }}</strong>
        <span v-if="details(item)" class="pc__details">{{ details(item) }}</span>
        <DsfrBadge v-if="item.state !== 'modèle'" :label="item.state" :type="item.state === 'validé' ? 'success' : item.state === 'rejeté' ? 'error' : 'info'" small />
      </button>
    </li>
  </ul>
  <p v-else class="pc__none">Page non classée.</p>
</template>

<style scoped>
.pc {
  display: flex;
  flex-wrap: wrap;
  gap: 0.5rem;
  margin: 0 0 0.75rem;
  padding: 0;
  list-style: none;
}

.pc__item {
  display: flex;
  align-items: center;
  gap: 0.5rem;
  margin: 0;
  padding: 0.25rem 0.75rem;
  border: 1px solid var(--border-default-grey);
  border-radius: 999px;
  font-size: 0.875rem;
}

.pc li {
  margin: 0;
  padding: 0;
}

.pc__item--selected {
  border-color: var(--border-action-high-blue-france);
  box-shadow: inset 0 0 0 1px var(--border-action-high-blue-france);
}

.pc__item--rejected strong {
  text-decoration: line-through;
  color: var(--text-mention-grey);
}

.pc__details,
.pc__none {
  font-size: 0.8125rem;
  color: var(--text-mention-grey);
}

.pc__none {
  margin: 0 0 0.75rem;
}
</style>
