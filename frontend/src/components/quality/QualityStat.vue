<script setup lang="ts">
/** Un chiffre, son libellé et une précision. */
defineProps<{ label: string; value: string; hint?: string }>();
</script>

<template>
  <div class="stat">
    <span class="stat__value">{{ value }}</span>
    <span class="stat__label">{{ label }}</span>
    <span v-if="hint" class="stat__hint">{{ hint }}</span>
  </div>
</template>

<style scoped>
.stat {
  display: flex;
  flex-direction: column;
  gap: 0.125rem;
  padding: 0.875rem 1rem;
  border: 1px solid var(--border-default-grey);
  border-radius: 0.75rem;
}

.stat__value {
  font-size: 1.5rem;
  font-weight: 700;
  line-height: 1.2;
}

.stat__label {
  font-size: 0.875rem;
}

.stat__hint {
  color: var(--text-mention-grey);
  font-size: 0.75rem;
}
</style>
