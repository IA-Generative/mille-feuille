<script setup lang="ts">
// La version mesurée, et de quoi en figer une nouvelle.
import type { ReferenceVersion } from "@/types/referenceSet";

defineProps<{ versions: ReferenceVersion[]; available: { pages: number; dossiers: number; setAside: number } }>();
const selected = defineModel<number>({ required: true });
const emit = defineEmits<{ freeze: [] }>();

const day = (iso: string) => new Date(iso).toLocaleDateString("fr-FR");
</script>

<template>
  <div class="rv">
    <div class="rv__pick">
      <label class="fr-label" for="reference-version">Version du jeu</label>
      <select id="reference-version" v-model="selected" class="fr-select">
        <option v-for="v in versions" :key="v.number" :value="v.number">
          n° {{ v.number }} · {{ day(v.createdAt) }} · {{ v.pages }} page(s), {{ v.dossiers }} dossier(s)
        </option>
      </select>
    </div>
    <div class="rv__freeze">
      <p class="rv__hint">
        Aujourd'hui : {{ available.pages }} page(s) vérifiée(s) dans {{ available.dossiers }} dossier(s).
        <template v-if="available.setAside">
          {{ available.setAside }} écartée(s) : des résultats y attendent une décision.
        </template>
      </p>
      <DsfrButton label="Figer une nouvelle version" secondary size="sm" :disabled="!available.pages" @click="emit('freeze')" />
    </div>
  </div>
</template>

<style scoped>
.rv {
  display: flex;
  flex-wrap: wrap;
  align-items: flex-end;
  justify-content: space-between;
  gap: 1rem;
}

.rv__pick {
  min-width: min(100%, 22rem);
}

.rv__freeze {
  display: flex;
  flex-wrap: wrap;
  align-items: center;
  gap: 0.75rem;
}

.rv__hint {
  margin: 0;
  font-size: 0.8125rem;
  color: var(--text-mention-grey);
}
</style>
