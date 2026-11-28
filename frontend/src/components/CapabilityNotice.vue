<script setup lang="ts">
/** Prévient, là où l'on s'apprête à s'en servir, qu'un traitement est indisponible. L'action reste possible. */
import { computed } from "vue";

import { useCapabilityNotices } from "@/composables/useWorkers";
import { CAPABILITY_LABELS, type Capability } from "@/types/workers";

const props = defineProps<{ capabilities: Capability[] }>();
const { problems } = useCapabilityNotices(props.capabilities);

const names = (state: "absent" | "degraded") =>
  problems.value.filter((p) => p.state === state).map((p) => CAPABILITY_LABELS[p.capability].toLowerCase());
const absent = computed(() => names("absent"));
const degraded = computed(() => names("degraded"));
</script>

<template>
  <div v-if="problems.length" class="fr-alert fr-alert--warning fr-alert--sm fr-mb-2w" role="status">
    <p v-if="absent.length">
      Indisponible pour le moment : {{ absent.join(", ") }}. Votre demande sera traitée plus tard.
    </p>
    <p v-if="degraded.length">En difficulté : {{ degraded.join(", ") }}. Le traitement risque d'échouer.</p>
  </div>
</template>
