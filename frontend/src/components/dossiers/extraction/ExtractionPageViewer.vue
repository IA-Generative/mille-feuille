<script setup lang="ts">
import type { ExtractionBox } from "@/types/dossierExtraction";

/** Image d'une page avec des rectangles numérotés par-dessus. `active` : indice du ou des groupes mis en avant. */
const props = defineProps<{
  src: string;
  alt: string;
  groups: { label: string; boxes: ExtractionBox[] }[];
  active: number | number[] | null;
  /** Où les valeurs ont été **demandées** : en pointillés, nommées, derrière les zones trouvées. */
  asked?: { label: string; boxes: ExtractionBox[] }[];
}>();
const emit = defineEmits<{ select: [index: number] }>();
const isActive = (index: number) => (Array.isArray(props.active) ? props.active.includes(index) : props.active === index);

const style = (box: ExtractionBox) => ({
  left: `${box.xMin * 100}%`,
  top: `${box.yMin * 100}%`,
  width: `${(box.xMax - box.xMin) * 100}%`,
  height: `${(box.yMax - box.yMin) * 100}%`,
});
</script>

<template>
  <div class="extraction-viewer">
    <img :src="src" :alt="alt" class="extraction-viewer__image" />
    <!-- Posé par-dessus l'image, à ses dimensions (tracé d'une zone). -->
    <slot />
    <template v-for="(zone, index) in asked ?? []" :key="`asked-${index}`">
      <span v-for="(box, i) in zone.boxes" :key="i" class="extraction-viewer__asked" :style="style(box)" aria-hidden="true">
        <span v-if="i === 0" class="extraction-viewer__asked-tag">{{ zone.label }}</span>
      </span>
    </template>
    <template v-for="(group, index) in groups" :key="index">
      <span
        v-for="(box, i) in group.boxes"
        :key="i"
        class="extraction-viewer__box"
        :class="{
          'extraction-viewer__box--active': isActive(index),
          'extraction-viewer__box--dim': active !== null && !isActive(index),
        }"
        :style="style(box)"
        aria-hidden="true"
        @click="emit('select', index)"
      >
        <span v-if="i === 0" class="extraction-viewer__tag">{{ group.label }}</span>
      </span>
    </template>
  </div>
</template>

<style scoped>
.extraction-viewer {
  position: relative;
  display: inline-block;
  max-width: 100%;
  line-height: 0;
  border-radius: 0.5rem;
  overflow: hidden;
  border: 1px solid var(--border-default-grey);
}

.extraction-viewer__image {
  display: block;
  max-width: 100%;
  height: auto;
}

.extraction-viewer__box {
  position: absolute;
  box-sizing: border-box;
  cursor: pointer;
  border: 2px solid var(--border-action-high-blue-france);
  background: color-mix(in srgb, var(--background-action-high-blue-france) 12%, transparent);
  border-radius: 2px;
  transition: opacity 0.15s;
}

.extraction-viewer__box--active {
  border-width: 3px;
  background: color-mix(in srgb, var(--background-action-high-blue-france) 28%, transparent);
}

.extraction-viewer__box--dim {
  opacity: 0.35;
}

.extraction-viewer__tag {
  position: absolute;
  left: -2px;
  top: -1.2rem;
  padding: 0 0.3rem;
  font-size: 0.7rem;
  line-height: 1.1rem;
  color: var(--text-inverted-blue-france);
  background: var(--background-action-high-blue-france);
  border-radius: 2px;
}

.extraction-viewer__asked {
  position: absolute;
  box-sizing: border-box;
  border: 2px dashed var(--text-default-grey);
  pointer-events: none;
}

.extraction-viewer__asked-tag {
  position: absolute;
  right: -2px;
  bottom: -1.2rem;
  padding: 0 0.3rem;
  font-size: 0.7rem;
  line-height: 1.1rem;
  white-space: nowrap;
  color: var(--text-default-grey);
  background: var(--background-default-grey);
  border: 1px dashed var(--text-default-grey);
}

@media (prefers-reduced-motion: reduce) {
  .extraction-viewer__box {
    transition: none;
  }
}
</style>
