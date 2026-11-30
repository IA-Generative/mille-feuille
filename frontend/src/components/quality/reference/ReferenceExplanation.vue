<script setup lang="ts">
import type { Explanation } from "@/components/quality/reference/explain";

defineProps<{ explanation: Explanation }>();
</script>

<template>
  <section class="rx" aria-labelledby="reference-explanation">
    <h3 id="reference-explanation" class="rx__title">En clair</h3>
    <p class="rx__headline">{{ explanation.headline }}</p>
    <div v-for="group in explanation.groups" :key="group.title">
      <h4 class="rx__group">{{ group.title }}</h4>
      <ul class="rx__list">
        <li v-for="line in group.lines" :key="line">{{ line }}</li>
      </ul>
    </div>
  </section>
</template>

<style scoped>
.rx {
  display: flex;
  flex-direction: column;
  gap: 0.5rem;
  max-width: 48rem;
  padding: 1rem 1.25rem;
  border-radius: 0.75rem;
  background: var(--background-alt-grey);
  font-size: 0.875rem;
}

.rx__title,
.rx__group,
.rx__headline,
.rx__list {
  margin: 0;
}

.rx__title {
  font-size: 1rem;
}

.rx__headline {
  font-size: 1rem;
}

.rx__group {
  font-size: 0.8125rem;
  color: var(--text-mention-grey);
}
</style>
