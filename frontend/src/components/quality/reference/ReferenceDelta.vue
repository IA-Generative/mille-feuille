<script setup lang="ts">
// Un écart : flèche et signe en plus de la couleur, qui n'est jamais le seul signal.
defineProps<{ points: number | null }>();
</script>

<template>
  <span v-if="points === null" class="rd rd--none">—</span>
  <span v-else-if="points === 0" class="rd rd--none">=</span>
  <span v-else class="rd" :class="points > 0 ? 'rd--up' : 'rd--down'">
    <span aria-hidden="true">{{ points > 0 ? "▲" : "▼" }}</span> {{ points > 0 ? "+" : "−" }}{{ Math.abs(points) }} pts
  </span>
</template>

<style scoped>
.rd {
  display: inline-block;
  padding: 0.125rem 0.5rem;
  border-radius: 999px;
  font-size: 0.8125rem;
  font-weight: 700;
  white-space: nowrap;
}

.rd--up {
  background: var(--background-contrast-success);
  color: var(--text-default-success);
}

.rd--down {
  background: var(--background-contrast-error);
  color: var(--text-default-error);
}

.rd--none {
  color: var(--text-mention-grey);
  font-weight: 400;
}
</style>
