<script setup lang="ts">
// La version mesurée, et de quoi en figer une nouvelle.
import { computed } from "vue";

import type { ReferenceAvailable, ReferenceVersion } from "@/types/referenceSet";

const props = defineProps<{ versions: ReferenceVersion[]; available: ReferenceAvailable; busy?: boolean }>();
const selected = defineModel<number | null>({ required: true });
const emit = defineEmits<{ freeze: [] }>();

const day = (iso: string) => new Date(iso).toLocaleDateString("fr-FR");
const aside = computed(() => {
  const { pending, unfinished, outdated } = props.available.setAside;
  return [
    pending && `${pending} où des résultats attendent une décision`,
    unfinished && `${unfinished} dont l'analyse du dossier n'a pas abouti`,
    outdated && `${outdated} à revérifier`,
  ].filter(Boolean);
});
</script>

<template>
  <div class="rv rf-card">
    <div class="rv__pick">
      <label class="rf-label" for="reference-version">Version du jeu</label>
      <select v-if="versions.length" id="reference-version" v-model="selected" class="rf-select">
        <option v-for="v in versions" :key="v.number" :value="v.number">
          n° {{ v.number }} · {{ day(v.createdAt) }}{{ v.author ? ` · ${v.author}` : "" }} · {{ v.pages }} page(s),
          {{ v.dossiers }} dossier(s)
        </option>
      </select>
      <p v-else class="rf-hint">Aucune version figée.</p>
    </div>
    <div class="rv__freeze">
      <p class="rf-hint rv__hint">
        Aujourd'hui : {{ available.pages }} page(s) vérifiée(s) dans {{ available.dossiers }} dossier(s).
        <template v-if="aside.length">Écartées : {{ aside.join(", ") }}.</template>
      </p>
      <button type="button" class="rv__button" :disabled="busy || !available.pages" @click="emit('freeze')">
        Figer une nouvelle version
      </button>
    </div>
  </div>
</template>

<style scoped>
.rv {
  display: flex;
  flex-wrap: wrap;
  align-items: center;
  justify-content: space-between;
  gap: 1rem;
  padding: 1rem 1.25rem;
}

.rv__pick {
  display: flex;
  flex-direction: column;
  gap: 0.375rem;
}

.rv__freeze {
  display: flex;
  flex-wrap: wrap;
  align-items: center;
  justify-content: flex-end;
  gap: 1rem;
  flex: 1;
}

.rv__hint {
  max-width: 24rem;
  text-align: right;
}

.rv__button {
  padding: 0.5rem 1.125rem;
  border-radius: 999px;
  background: var(--background-action-high-blue-france);
  color: var(--text-inverted-blue-france);
  font-size: 0.875rem;
  font-weight: 500;
}

.rv__button:hover:not(:disabled) {
  background-color: var(--background-action-high-blue-france-hover);
}

.rv__button:disabled {
  opacity: 0.5;
}
</style>
