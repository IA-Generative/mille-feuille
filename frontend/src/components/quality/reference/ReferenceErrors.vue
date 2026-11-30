<script setup lang="ts">
// Les erreurs une par une. L'ouverture de la page dans la liseuse viendra avec les vraies données.
import { computed, ref, watch } from "vue";

import PaginationBar from "@/components/PaginationBar.vue";
import { useListView } from "@/composables/useListView";
import type { ReferenceError } from "@/types/referenceSet";

const props = defineProps<{ errors: (ReferenceError & { status?: "new" | "solved" | "still" })[] }>();

const STATUSES = { new: "Nouvelle", solved: "Résolue", still: "Toujours là" } as const;
const compared = computed(() => props.errors.some((e) => e.status));
const count = (status: keyof typeof STATUSES) => props.errors.filter((e) => e.status === status).length;

const TYPES = { missed: "Manqué", wrong: "Faux", extra: "En trop" } as const;
const type = ref<"" | ReferenceError["type"]>("");
const shown = computed(() => props.errors.filter((e) => !type.value || e.type === type.value));
const { pageIndex, pageSize, paged } = useListView(shown, (e) => e.name);
watch([type, () => props.errors], () => (pageIndex.value = 0));
</script>

<template>
  <details class="re rf-card">
    <summary>
      <template v-if="compared">Erreurs : {{ count("new") }} nouvelle(s), {{ count("solved") }} résolue(s), {{ count("still") }} toujours là</template>
      <template v-else>Erreurs ({{ errors.length }})</template>
    </summary>
    <div class="re__filter">
      <label class="fr-sr-only" for="reference-error-type">Type d'erreur</label>
      <select id="reference-error-type" v-model="type" class="rf-select">
        <option value="">Toutes</option>
        <option v-for="(label, key) in TYPES" :key="key" :value="key">{{ label }}</option>
      </select>
    </div>
    <p v-if="!shown.length" class="re__hint">Aucune erreur de ce type.</p>
    <ul v-else class="re__list">
      <li v-for="error in paged" :key="error.id" class="re__item">
        <span>
          <span v-if="error.status" class="re__status" :class="`re__status--${error.status}`">{{ STATUSES[error.status] }}</span>
          <strong>{{ TYPES[error.type] }}</strong> · {{ error.name }}
        </span>
        <span v-if="error.expected !== null">Attendu : « {{ error.expected }} »</span>
        <span v-if="error.found !== null">Trouvé : « {{ error.found }} »</span>
        <span class="re__hint">{{ error.documentName }}, page {{ error.page }}</span>
      </li>
    </ul>
    <PaginationBar v-model:page-index="pageIndex" v-model:page-size="pageSize" :total="shown.length" label="Erreurs par page" />
  </details>
</template>

<style scoped>
.re__filter {
  margin-bottom: 0.75rem;
}

.re__list {
  display: flex;
  flex-direction: column;
  padding: 0;
  list-style: none;
}

.re__item {
  display: flex;
  flex-direction: column;
  gap: 0.125rem;
  padding: 0.75rem 0;
  border-top: 1px solid var(--rf-line);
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
