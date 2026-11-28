<script setup lang="ts">
/** Dans la conversation, à la fin d'une étape : les résultats à relire, les moins sûrs d'abord. */
import { computed, ref } from "vue";
import { RouterLink } from "vue-router";

import ElementVerdictBar from "@/components/quality/ElementVerdictBar.vue";
import type { ReviewCard } from "@/composables/useReviewCards";

const props = defineProps<{ card: ReviewCard; dossierId: string; disabled?: boolean }>();

const SHOWN = 5;
const expanded = ref(false);
const sorted = computed(() => [...props.card.items].sort((a, b) => (a.confidence ?? 0) - (b.confidence ?? 0)));
const shown = computed(() => (expanded.value ? sorted.value : sorted.value.slice(0, SHOWN)));
const hidden = computed(() => sorted.value.length - shown.value.length);
const title = computed(() => (props.card.step === "classification" ? "Classification terminée" : "Extraction terminée"));
const place = (entry: ReviewCard["items"][number]) =>
  [entry.documentName, entry.page ? `page ${entry.page}` : null, entry.confidence !== null ? percent(entry.confidence) : null]
    .filter(Boolean)
    .join(" · ");
const percent = (value: number | null) => (value === null ? "" : `confiance ${Math.round(value * 100)} %`);
</script>

<template>
  <article class="review" :aria-labelledby="`${card.id}-title`">
    <header class="review__header">
      <h3 :id="`${card.id}-title`" class="review__title">{{ title }}</h3>
      <span class="review__meta">{{ card.items.length }} résultats · les moins sûrs d'abord</span>
    </header>
    <ul class="review__items">
      <li v-for="entry in shown" :key="entry.elementId" class="review__item">
        <div class="review__line">
          <span><strong>{{ entry.name }}</strong> : {{ entry.value }}</span>
          <span class="review__meta">{{ place(entry) }}</span>
        </div>
        <ElementVerdictBar :dossier-id="dossierId" :analysis-id="card.analysisId" :element-id="entry.elementId" :version-id="entry.versionId" :label="`${entry.name}, ${entry.value}`" :disabled="disabled" />
      </li>
    </ul>
    <div class="review__footer">
      <button v-if="hidden > 0" type="button" class="fr-link fr-text--sm" @click="expanded = true">Voir les {{ hidden }} autres</button>
      <RouterLink :to="`/dossiers/${dossierId}/analyse`" class="fr-link fr-text--sm">Corriger dans l'analyse du dossier</RouterLink>
    </div>
  </article>
</template>

<style scoped>
.review {
  margin: 0.75rem 0;
  padding: 1rem 1.25rem;
  border: 1px solid var(--border-default-grey);
  border-radius: 0.75rem;
}

.review__header {
  display: flex;
  flex-wrap: wrap;
  align-items: baseline;
  justify-content: space-between;
  gap: 0.5rem;
}

.review__title {
  margin: 0;
  font-size: 1rem;
}

.review__meta {
  color: var(--text-mention-grey);
  font-size: 0.8125rem;
}

.review__items {
  margin: 0.5rem 0 0;
  padding: 0;
  list-style: none;
}

.review__item {
  padding: 0.5rem 0;
  border-top: 1px solid var(--border-default-grey);
}

.review__line {
  display: flex;
  flex-wrap: wrap;
  justify-content: space-between;
  gap: 0.5rem;
  font-size: 0.875rem;
}

.review__footer {
  display: flex;
  flex-wrap: wrap;
  justify-content: space-between;
  gap: 0.75rem;
  margin-top: 0.5rem;
}
</style>
