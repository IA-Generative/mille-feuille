<script setup lang="ts">
/** Les groupes d'extraction dans la présentation : une carte par objet, pour voir quelles valeurs vont ensemble. */
import type { PresentationGroup, PresentationObject } from "@/types/dossierPresentation";

defineProps<{ groups: PresentationGroup[] }>();

const title = (group: PresentationGroup, object: PresentationObject) =>
  group.single ? group.name : `${group.name} ${object.number}`;
</script>

<template>
  <div class="presentation-objects">
    <template v-for="group in groups" :key="group.name">
      <section
        v-for="object in group.objects"
        :key="`${object.document ?? ''}-${object.number}`"
        class="presentation-objects__card"
        :aria-label="[title(group, object), object.document].filter(Boolean).join(', ')"
      >
        <h3 class="presentation-objects__title">
          {{ title(group, object) }}
          <span v-if="object.document" class="presentation-objects__muted">{{ object.document }}</span>
        </h3>
        <dl class="presentation-objects__values">
          <div v-for="(value, index) in object.values" :key="index" class="presentation-objects__row">
            <dt>{{ value.name }}</dt>
            <dd>
              {{ value.value }}
              <span v-if="value.page" class="presentation-objects__muted">p. {{ value.page }}</span>
              <span v-if="value.review" class="fr-badge fr-badge--sm fr-badge--warning fr-badge--no-icon">à revoir</span>
            </dd>
          </div>
        </dl>
      </section>
    </template>
  </div>
</template>

<style scoped>
.presentation-objects {
  display: grid;
  gap: 0.75rem;
}

.presentation-objects__card {
  padding: 0.75rem 1rem;
  border: 1px solid var(--border-default-grey);
  border-radius: 0.75rem;
}

.presentation-objects__title {
  display: flex;
  flex-wrap: wrap;
  align-items: baseline;
  gap: 0.5rem;
  margin: 0 0 0.375rem;
  font-size: 0.9375rem;
}

.presentation-objects__values {
  display: grid;
  gap: 0.375rem;
  margin: 0;
}

.presentation-objects__row {
  display: grid;
  grid-template-columns: minmax(8rem, 40%) 1fr;
  gap: 0.75rem;
  font-size: 0.9375rem;
}

.presentation-objects dt {
  padding: 0;
  color: var(--text-mention-grey);
}

.presentation-objects dd {
  margin: 0;
  padding: 0;
  overflow-wrap: anywhere;
}

.presentation-objects dd .fr-badge {
  margin-left: 0.5rem;
}

.presentation-objects__muted {
  margin-left: 0.5rem;
  font-size: 0.75rem;
  font-weight: 400;
  color: var(--text-mention-grey);
}

@media (max-width: 36rem) {
  .presentation-objects__row {
    grid-template-columns: 1fr;
    gap: 0;
  }
}
</style>
