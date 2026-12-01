<script setup lang="ts">
import { computed } from "vue";

import { entityWarnings } from "@/composables/useEntityTips";
import type { EntityDefinition } from "@/types/analyse";

const props = defineProps<{ entity: EntityDefinition }>();
const emit = defineEmits<{ semantic: [] }>();

const warnings = computed(() => entityWarnings(props.entity));
</script>

<template>
  <div class="entity-nature-help">
    <p class="fr-hint-text fr-mb-0">
      Faut-il comprendre le texte pour choisir la bonne valeur (un rôle, une date parmi d'autres, une déduction) ? Oui :
      <strong>sémantique</strong>. Non, sa forme suffit à la reconnaître (un code, un numéro d'article) : <strong>simple</strong>. En cas de
      doute : sémantique.
    </p>
    <div role="status">
      <template v-if="warnings.length > 0">
        <p v-for="warning in warnings" :key="warning.key" class="fr-info-text entity-nature-help__warning">{{ warning.message }}</p>
        <DsfrButton label="Passer en sémantique" secondary size="sm" class="fr-mt-1w" @click="emit('semantic')" />
      </template>
    </div>
  </div>
</template>

<style scoped>
/* Un conseil, pas une erreur : la saisie reste valable. */
.entity-nature-help__warning {
  color: var(--text-default-warning);
  margin: 0.25rem 0 0;
}

.entity-nature-help__warning::before {
  background-color: var(--text-default-warning);
}
</style>
