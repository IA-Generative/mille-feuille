<script setup lang="ts">
import type { Explanation } from "@/components/quality/reference/explain";

defineProps<{ explanation: Explanation }>();
</script>

<template>
  <section class="rx rf-card" aria-labelledby="reference-explanation">
    <h3 id="reference-explanation" class="rf-label rx__title">En clair</h3>
    <p class="rx__headline">{{ explanation.headline }}</p>
    <div v-if="explanation.groups.length" class="rx__groups">
      <div v-for="group in explanation.groups" :key="group.title" class="rx__group">
        <h4 class="rx__name">{{ group.title }}</h4>
        <ul class="rx__list">
          <li v-for="line in group.lines" :key="line">{{ line }}</li>
        </ul>
      </div>
    </div>
  </section>
</template>

<style scoped>
.rx {
  padding: 1.25rem 1.5rem;
}

.rx__title {
  margin: 0 0 0.5rem;
}

.rx__headline {
  max-width: 52rem;
  margin: 0;
  font-size: 1.125rem;
  line-height: 1.6;
}

.rx__groups {
  display: grid;
  grid-template-columns: repeat(auto-fit, minmax(18rem, 1fr));
  gap: 0.75rem;
  margin-top: 1rem;
}

.rx__group {
  padding: 0.875rem 1rem;
  border-radius: 0.875rem;
  background: var(--background-alt-grey);
  font-size: 0.875rem;
}

.rx__name {
  margin: 0 0 0.375rem;
  font-size: 0.875rem;
}

.rx__list {
  margin: 0;
  padding: 0;
  list-style: none;
}

.rx__list li + li {
  margin-top: 0.375rem;
}
</style>
