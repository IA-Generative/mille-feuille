<script setup lang="ts">
// Les erreurs une par une. L'ouverture de la page dans la liseuse viendra avec les vraies données.
import { computed, ref } from "vue";

import type { ReferenceError } from "@/types/referenceSet";

const props = defineProps<{ errors: ReferenceError[] }>();

const TYPES = { missed: "Manqué", wrong: "Faux", extra: "En trop" } as const;
const type = ref<"" | ReferenceError["type"]>("");
const shown = computed(() => props.errors.filter((e) => !type.value || e.type === type.value));
</script>

<template>
  <details class="re">
    <summary>Erreurs ({{ errors.length }})</summary>
    <div class="re__filter">
      <label class="fr-label" for="reference-error-type">Type d'erreur</label>
      <select id="reference-error-type" v-model="type" class="fr-select">
        <option value="">Toutes</option>
        <option v-for="(label, key) in TYPES" :key="key" :value="key">{{ label }}</option>
      </select>
    </div>
    <p v-if="!shown.length" class="re__hint">Aucune erreur de ce type.</p>
    <ul v-else class="re__list">
      <li v-for="error in shown" :key="error.id" class="re__item">
        <span><strong>{{ TYPES[error.type] }}</strong> · {{ error.name }}</span>
        <span v-if="error.expected !== null">Attendu : « {{ error.expected }} »</span>
        <span v-if="error.found !== null">Trouvé : « {{ error.found }} »</span>
        <span class="re__hint">{{ error.documentName }}, page {{ error.page }}</span>
      </li>
    </ul>
  </details>
</template>

<style scoped>
.re summary {
  font-size: 0.875rem;
}

.re__filter {
  max-width: 14rem;
  margin: 0.75rem 0;
}

.re__list {
  display: flex;
  flex-direction: column;
  gap: 0.5rem;
  margin: 0;
  padding: 0;
  list-style: none;
}

.re__item {
  display: flex;
  flex-direction: column;
  gap: 0.125rem;
  padding: 0.75rem 1rem;
  border: 1px solid var(--border-default-grey);
  border-radius: 0.75rem;
  font-size: 0.875rem;
}

.re__hint {
  font-size: 0.8125rem;
  color: var(--text-mention-grey);
}
</style>
