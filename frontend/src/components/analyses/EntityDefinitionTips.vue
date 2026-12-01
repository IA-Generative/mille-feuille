<script setup lang="ts">
import { computed } from "vue";

import { definitionTips } from "@/composables/useEntityTips";
import type { EntityNature } from "@/types/analyse";

const props = defineProps<{ nature: EntityNature }>();
const content = computed(() => definitionTips[props.nature]);
</script>

<template>
  <details class="entity-definition-tips">
    <summary class="fr-text--sm fr-mb-0">Comment écrire cette définition</summary>
    <ul class="fr-text--sm fr-mb-1v">
      <li v-for="tip in content.tips" :key="tip">{{ tip }}</li>
    </ul>
    <p class="fr-text--sm fr-mb-0">Exemple : <em>{{ content.example }}</em></p>
  </details>
</template>

<style scoped>
.entity-definition-tips summary {
  cursor: pointer;
}
</style>
