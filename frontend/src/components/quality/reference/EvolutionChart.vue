<script setup lang="ts">
// Courbes de taux (0 à 100 %) : un seul axe, légende et valeurs en bout de ligne, détail au survol et aux flèches.
import { computed, onBeforeUnmount, onMounted, ref } from "vue";

import { percent } from "@/components/quality/reference/scores";

const props = defineProps<{ labels: string[]; series: { name: string; values: (number | null)[] }[]; title: string }>();

const HEIGHT = 240;
const M = { top: 12, right: 52, bottom: 28, left: 44 };
const TICKS = [0, 0.25, 0.5, 0.75, 1];

const root = ref<HTMLElement | null>(null);
const width = ref(640);
let observer: ResizeObserver | null = null;
onMounted(() => {
  if (typeof ResizeObserver === "undefined" || !root.value) return;
  observer = new ResizeObserver(([entry]) => (width.value = Math.max(280, entry.contentRect.width)));
  observer.observe(root.value);
});
onBeforeUnmount(() => observer?.disconnect());

const inner = computed(() => width.value - M.left - M.right);
const x = (i: number) => M.left + (props.labels.length > 1 ? (i * inner.value) / (props.labels.length - 1) : inner.value / 2);
const y = (v: number) => M.top + (1 - v) * (HEIGHT - M.top - M.bottom);

/** Une valeur absente (aucun cas) coupe la ligne au lieu de tomber à zéro. */
const path = (values: (number | null)[]) =>
  values
    .map((v, i) => (v === null ? "" : `${i === 0 || values[i - 1] === null ? "M" : "L"}${x(i)},${y(v)}`))
    .join("");

/** Valeurs en bout de ligne, écartées pour ne pas se chevaucher. */
const ends = computed(() => {
  const found = props.series
    .map((s, slot) => ({ slot, value: s.values[s.values.length - 1] ?? null }))
    .filter((e): e is { slot: number; value: number } => e.value !== null)
    .map((e) => ({ ...e, at: y(e.value) }))
    .sort((a, b) => a.at - b.at);
  found.forEach((e, i) => {
    if (i && e.at - found[i - 1].at < 14) e.at = found[i - 1].at + 14;
  });
  return found;
});

// Un libellé sur deux (ou plus) quand la place manque.
const every = computed(() => Math.max(1, Math.ceil((props.labels.length * 64) / Math.max(inner.value, 1))));

const active = ref<number | null>(null);
function onMove(event: PointerEvent) {
  const box = (event.currentTarget as SVGElement).getBoundingClientRect();
  const ratio = (event.clientX - box.left - M.left) / inner.value;
  active.value = Math.min(props.labels.length - 1, Math.max(0, Math.round(ratio * (props.labels.length - 1))));
}
function onKey(event: KeyboardEvent) {
  const step = event.key === "ArrowRight" ? 1 : event.key === "ArrowLeft" ? -1 : 0;
  if (!step) return;
  event.preventDefault();
  const from = active.value ?? (step > 0 ? -1 : props.labels.length);
  active.value = Math.min(props.labels.length - 1, Math.max(0, from + step));
}
const spoken = computed(() =>
  active.value === null
    ? ""
    : `${props.labels[active.value]} : ${props.series.map((s) => `${s.name} ${percent(s.values[active.value!] ?? null)}`).join(", ")}`,
);
</script>

<template>
  <div ref="root" class="chart">
    <ul class="chart__legend">
      <li v-for="(s, slot) in series" :key="s.name"><span class="chart__key" :class="`chart__key--${slot}`" />{{ s.name }}</li>
    </ul>
    <div class="chart__plot">
      <svg
        :width="width"
        :height="HEIGHT"
        role="img"
        :aria-label="`${title}. Flèches gauche et droite pour lire chaque version.`"
        tabindex="0"
        @pointermove="onMove"
        @pointerleave="active = null"
        @blur="active = null"
        @keydown="onKey"
      >
        <g v-for="tick in TICKS" :key="tick">
          <line class="chart__grid" :x1="M.left" :x2="width - M.right" :y1="y(tick)" :y2="y(tick)" />
          <text class="chart__tick" :x="M.left - 8" :y="y(tick) + 4" text-anchor="end">{{ percent(tick) }}</text>
        </g>
        <template v-for="(label, i) in labels" :key="label">
          <text v-if="(labels.length - 1 - i) % every === 0" class="chart__tick" :x="x(i)" :y="HEIGHT - 8" text-anchor="middle">
            {{ label }}
          </text>
        </template>
        <line v-if="active !== null" class="chart__cross" :x1="x(active)" :x2="x(active)" :y1="y(1)" :y2="y(0)" />
        <g v-for="(s, slot) in series" :key="s.name">
          <path class="chart__line" :class="`chart__line--${slot}`" :d="path(s.values)" />
          <template v-for="(v, i) in s.values" :key="i">
            <circle v-if="v !== null" class="chart__dot" :class="`chart__dot--${slot}`" :cx="x(i)" :cy="y(v)" :r="active === i ? 6 : 4" />
          </template>
        </g>
        <text v-for="end in ends" :key="end.slot" class="chart__end" :x="width - M.right + 10" :y="end.at + 4">
          {{ percent(end.value) }}
        </text>
      </svg>
      <div
        v-if="active !== null"
        class="chart__tip"
        :style="x(active) > width / 2 ? { right: `${width - x(active) + 12}px` } : { left: `${x(active) + 12}px` }"
      >
        <strong>{{ labels[active] }}</strong>
        <span v-for="(s, slot) in series" :key="s.name">
          <span class="chart__key" :class="`chart__key--${slot}`" />{{ s.name }} : {{ percent(s.values[active] ?? null) }}
        </span>
      </div>
    </div>
    <p class="fr-sr-only" aria-live="polite">{{ spoken }}</p>
  </div>
</template>

<style scoped>
.chart {
  --series-0: #2a78d6;
  --series-1: #eb6834;
  --series-2: #1baf7a;
  max-width: 48rem;
}

:root[data-fr-theme="dark"] .chart {
  --series-0: #3987e5;
  --series-1: #d95926;
  --series-2: #199e70;
}

.chart__legend {
  display: flex;
  flex-wrap: wrap;
  gap: 1rem;
  margin: 0 0 0.5rem;
  padding: 0;
  list-style: none;
  font-size: 0.8125rem;
}

.chart__key {
  display: inline-block;
  width: 0.625rem;
  height: 0.625rem;
  margin-right: 0.375rem;
  border-radius: 50%;
}

.chart__key--0 { background: var(--series-0); }
.chart__key--1 { background: var(--series-1); }
.chart__key--2 { background: var(--series-2); }

.chart__plot {
  position: relative;
}

.chart__plot svg {
  display: block;
  max-width: 100%;
  overflow: visible;
}

.chart__grid,
.chart__cross {
  stroke: var(--border-default-grey);
  stroke-width: 1;
}

.chart__cross {
  stroke: var(--border-plain-grey);
}

.chart__tick,
.chart__end {
  fill: var(--text-mention-grey);
  font-size: 0.75rem;
}

.chart__end {
  fill: var(--text-default-grey);
  font-weight: 700;
}

.chart__line {
  fill: none;
  stroke-width: 2;
  stroke-linejoin: round;
  stroke-linecap: round;
}

.chart__line--0 { stroke: var(--series-0); }
.chart__line--1 { stroke: var(--series-1); }
.chart__line--2 { stroke: var(--series-2); }

.chart__dot {
  stroke: var(--background-default-grey);
  stroke-width: 2;
}

.chart__dot--0 { fill: var(--series-0); }
.chart__dot--1 { fill: var(--series-1); }
.chart__dot--2 { fill: var(--series-2); }

.chart__tip {
  position: absolute;
  top: 0.5rem;
  display: flex;
  flex-direction: column;
  padding: 0.5rem 0.75rem;
  border: 1px solid var(--border-default-grey);
  border-radius: 0.5rem;
  background: var(--background-overlap-grey);
  font-size: 0.8125rem;
  white-space: nowrap;
  pointer-events: none;
}
</style>
