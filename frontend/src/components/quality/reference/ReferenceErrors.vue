<script setup lang="ts">
// Les erreurs une par une. L'ouverture de la page dans la liseuse viendra avec les vraies données.
import { computed, ref } from "vue";

import type { ReferenceError } from "@/types/referenceSet";

const props = defineProps<{ errors: (ReferenceError & { status?: "new" | "solved" | "still" })[] }>();

const STATUSES = { new: "Nouvelle", solved: "Résolue", still: "Toujours là" } as const;
const compared = computed(() => props.errors.some((e) => e.status));
const count = (status: keyof typeof STATUSES) => props.errors.filter((e) => e.status === status).length;

const TYPES = { missed: "Manqué", wrong: "Faux", extra: "En trop" } as const;
const type = ref<"" | ReferenceError["type"]>("");
const shown = computed(() => props.errors.filter((e) => !type.value || e.type === type.value));
</script>

<template>
  <details class="re">
    <summary>
      <template v-if="compared">Erreurs : {{ count("new") }} nouvelle(s), {{ count("solved") }} résolue(s), {{ count("still") }} toujours là</template>
      <template v-else>Erreurs ({{ errors.length }})</template>
    </summary>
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
        <span>
          <span v-if="error.status" class="re__status" :class="`re__status--${error.status}`">{{ STATUSES[error.status] }}</span>
          <strong>{{ TYPES[error.type] }}</strong> · {{ error.name }}
        </span>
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

.re__status {
  display: inline-block;
  margin-right: 0.5rem;
  padding: 0 0.5rem;
  border-radius: 999px;
  background: var(--background-contrast-grey);
  font-size: 0.75rem;
}

.re__status--new {
  background: var(--background-contrast-error);
  color: var(--text-default-error);
}

.re__status--solved {
  background: var(--background-contrast-success);
  color: var(--text-default-success);
}

.re__hint {
  font-size: 0.8125rem;
  color: var(--text-mention-grey);
}
</style>
