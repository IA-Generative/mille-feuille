<script setup lang="ts">
// Les erreurs une par une, telles que le serveur les pagine et les filtre.
import { RouterLink } from "vue-router";

import PaginationBar from "@/components/PaginationBar.vue";
import type { ErrorCounts, ReferenceError } from "@/types/referenceSet";

defineProps<{ errors: ReferenceError[]; total: number; hidden: number; counts: ErrorCounts | null }>();
const type = defineModel<"" | ReferenceError["type"]>("type", { required: true });
const pageIndex = defineModel<number>("pageIndex", { required: true });
const pageSize = defineModel<number>("pageSize", { required: true });

const STATUSES = { new: "Nouvelle", solved: "Résolue", still: "Toujours là" } as const;
const TYPES = { missed: "Manqué", wrong: "Faux", extra: "En trop" } as const;
const viewer = (error: ReferenceError) => ({
  name: "dossier-detail",
  params: { id: error.dossierId },
  query: { document: error.documentId, page: String(error.page) },
});
</script>

<template>
  <details class="re rf-card">
    <summary>
      <template v-if="counts">Erreurs : {{ counts.new }} nouvelle(s), {{ counts.solved }} résolue(s), {{ counts.still }} toujours là</template>
      <template v-else>Erreurs{{ type ? "" : ` (${total})` }}</template>
    </summary>
    <div class="re__filter">
      <label class="fr-sr-only" for="reference-error-type">Type d'erreur</label>
      <select id="reference-error-type" v-model="type" class="rf-select">
        <option value="">Toutes</option>
        <option v-for="(label, key) in TYPES" :key="key" :value="key">{{ label }}</option>
      </select>
    </div>
    <p v-if="hidden" class="re__hint">{{ hidden }} erreur(s) dans des dossiers auxquels vous n'avez pas accès.</p>
    <p v-if="!errors.length" class="re__hint">Aucune erreur à montrer.</p>
    <ul v-else class="re__list">
      <li v-for="error in errors" :key="`${error.id}-${error.status}`" class="re__item">
        <span>
          <span v-if="error.status" class="re__status" :class="`re__status--${error.status}`">{{ STATUSES[error.status] }}</span>
          <strong>{{ TYPES[error.type] }}</strong> · {{ error.name }}
        </span>
        <span v-if="error.expected !== null">Attendu : « {{ error.expected }} »</span>
        <span v-if="error.found !== null">Trouvé : « {{ error.found }} »</span>
        <RouterLink class="re__link" :to="viewer(error)">{{ error.documentName }}, page {{ error.page }}</RouterLink>
      </li>
    </ul>
    <PaginationBar v-model:page-index="pageIndex" v-model:page-size="pageSize" :total="total" label="Erreurs par page" />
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

.re__link {
  align-self: flex-start;
  font-size: 0.8125rem;
}

.re__hint {
  font-size: 0.8125rem;
  color: var(--text-mention-grey);
}
</style>
