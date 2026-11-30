<script setup lang="ts">
import { onMounted, ref } from "vue";

import type { Rect } from "@/composables/useViewerValidation";

import { fromPoints, nudge } from "./zoneGeometry";

// Tracer la zone d'une valeur sur l'image : à la souris ou au doigt, ajustable au clavier. Posé par-dessus l'image,
// aux mêmes dimensions : les coordonnées sont des fractions de la page, quelle que soit la taille d'affichage.
const rect = defineModel<Rect>({ required: true });
const emit = defineEmits<{ save: []; cancel: [] }>();

const surface = ref<HTMLElement | null>(null);
let origin: { x: number; y: number } | null = null;

function point(event: PointerEvent) {
  const box = surface.value!.getBoundingClientRect();
  return { x: (event.clientX - box.left) / box.width, y: (event.clientY - box.top) / box.height };
}
function start(event: PointerEvent) {
  origin = point(event);
  surface.value?.setPointerCapture?.(event.pointerId);
}
function move(event: PointerEvent) {
  if (!origin) return;
  const to = point(event);
  rect.value = fromPoints(origin.x, origin.y, to.x, to.y) ?? rect.value;
}
const stop = () => (origin = null);

function onKey(event: KeyboardEvent) {
  event.stopPropagation(); // les raccourcis de la liseuse ne s'appliquent pas pendant le tracé
  if (event.key === "Enter") emit("save");
  else if (event.key === "Escape") emit("cancel");
  else if (event.key.startsWith("Arrow")) rect.value = nudge(rect.value, event.key, event.shiftKey);
  else return;
  event.preventDefault();
}
onMounted(() => surface.value?.focus());
</script>

<template>
  <div
    ref="surface"
    class="ze"
    tabindex="0"
    role="application"
    aria-label="Tracer la zone : faites glisser, ou déplacez avec les flèches et redimensionnez avec Maj et les flèches. Entrée enregistre, Échap annule."
    @pointerdown.prevent="start"
    @pointermove="move"
    @pointerup="stop"
    @pointercancel="stop"
    @keydown="onKey"
  >
    <span class="ze__rect" :style="{ left: `${rect.xMin * 100}%`, top: `${rect.yMin * 100}%`, width: `${(rect.xMax - rect.xMin) * 100}%`, height: `${(rect.yMax - rect.yMin) * 100}%` }" />
  </div>
</template>

<style scoped>
.ze {
  position: absolute;
  inset: 0;
  z-index: 3;
  cursor: crosshair;
  touch-action: none;
}

.ze__rect {
  position: absolute;
  box-sizing: border-box;
  border: 3px solid var(--border-action-high-blue-france);
  background: color-mix(in srgb, var(--background-action-high-blue-france) 20%, transparent);
}
</style>
