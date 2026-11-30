<script setup lang="ts">
import type { Visibility } from "@/types/access";

// Pastille « Restreint » ou « Personnel » (icône + libellé : jamais la couleur seule). Rien n'est affiché pour un dossier
// « Selon l'analyse ».
defineProps<{ visibility?: Visibility }>();
</script>

<template>
  <span
    v-if="visibility === 'restricted'"
    class="fr-badge fr-badge--sm fr-badge--no-icon access-badge"
    title="Accès restreint à certains groupes"
  >
    <VIcon name="ri-lock-line" scale="0.7" /> Restreint
  </span>
  <span v-else-if="visibility === 'personal'" class="fr-badge fr-badge--sm fr-badge--no-icon access-badge" title="Visible de son créateur seulement">
    <VIcon name="ri-user-line" scale="0.7" /> Personnel
  </span>
</template>

<style scoped>
.access-badge {
  display: inline-flex;
  align-items: center;
  gap: 0.25rem;
  background: var(--background-contrast-grey);
  color: var(--text-default-grey);
}
</style>
