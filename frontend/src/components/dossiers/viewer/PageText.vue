<script setup lang="ts">
import { computed, nextTick, ref, watch } from "vue";

import { segments, selectionIn, type Range, type Selected } from "@/composables/textSegments";

// Le texte extrait d'une page, avec les passages d'où viennent les valeurs, numérotés comme leurs zones. Les numéros
// sont dessinés par le style : une sélection copiée ne les emporte pas.
const props = defineProps<{ content: string; ranges: Range[]; active: number | number[] | null; selected: number | null }>();
const isActive = (index: number) => (Array.isArray(props.active) ? props.active.includes(index) : props.active === index);
const emit = defineEmits<{ select: [index: number]; selection: [selected: Selected | null] }>();
const readSelection = () => root.value && emit("selection", selectionIn(root.value, window.getSelection()));

const parts = computed(() => segments(props.content, props.ranges));
const root = ref<HTMLElement | null>(null);

watch(
  () => props.selected,
  async (index) => {
    if (index === null) return;
    await nextTick();
    root.value?.querySelector(`[data-values~="${index}"]`)?.scrollIntoView?.({ block: "nearest" });
  },
  { immediate: true },
);
</script>

<template>
  <!-- Pas d'espace entre les balises : le <pre> les afficherait. -->
  <pre ref="root" class="pt" tabindex="0" @mouseup="readSelection" @keyup="readSelection"><template v-for="(part, i) in parts" :key="i"><mark
    v-if="part.indexes.length"
    class="pt__mark"
    :class="{ 'pt__mark--active': part.indexes.some(isActive), 'pt__mark--overlap': part.indexes.length > 1 }"
    :data-values="part.indexes.join(' ')"
    :data-number="part.starts.length ? part.starts.map((n) => n + 1).join(',') : null"
    @click="emit('select', part.indexes[0])"
  >{{ part.text }}</mark><template v-else>{{ part.text }}</template></template></pre>
</template>

<style scoped>
.pt {
  margin: 0;
  white-space: pre-wrap;
  overflow-wrap: anywhere;
  font-size: 0.8125rem;
  line-height: 1.9;
}

.pt__mark {
  padding: 0.0625rem 0;
  color: inherit;
  cursor: pointer;
  background: color-mix(in srgb, var(--background-action-high-blue-france) 12%, transparent);
  border-bottom: 2px solid var(--border-action-high-blue-france);
}

.pt__mark--overlap {
  border-bottom-style: double;
  border-bottom-width: 4px;
}

.pt__mark--active {
  background: color-mix(in srgb, var(--background-action-high-blue-france) 35%, transparent);
}

.pt__mark[data-number]::before {
  content: attr(data-number);
  margin-right: 0.25rem;
  padding: 0 0.25rem;
  font-size: 0.6875rem;
  border-radius: 999px;
  color: var(--text-inverted-blue-france);
  background: var(--background-action-high-blue-france);
}
</style>
