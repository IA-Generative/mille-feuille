<script setup lang="ts">
/** Une instance : son nom, sa version, sa charge, ses files, ses modèles et son dernier battement. */
import { computed } from "vue";

import WorkerStateBadge from "@/components/admin/workers/WorkerStateBadge.vue";
import type { WorkerInstance } from "@/types/workers";

const props = defineProps<{ instance: WorkerInstance }>();

const name = computed(() => props.instance.instanceId.replace(/^celery@/, ""));
const lastBeat = computed(() => {
  const seconds = Math.max(0, Math.round((Date.now() - new Date(props.instance.lastBeatAt).getTime()) / 1000));
  return seconds < 60 ? `il y a ${seconds} s` : `il y a ${Math.round(seconds / 60)} min`;
});
</script>

<template>
  <li class="instance">
    <div class="instance__header">
      <strong class="instance__name">{{ name }}</strong>
      <WorkerStateBadge :state="instance.state" />
    </div>
    <dl class="instance__facts">
      <div><dt>Version</dt><dd>{{ instance.version }}</dd></div>
      <div><dt>Charge</dt><dd>{{ instance.activeTasks }}/{{ instance.concurrency }}</dd></div>
      <div><dt>Files</dt><dd>{{ instance.queues.join(", ") }}</dd></div>
      <div v-if="instance.models.length"><dt>Modèles</dt><dd>{{ instance.models.join(", ") }}</dd></div>
      <div><dt>Dernier battement</dt><dd>{{ lastBeat }}</dd></div>
    </dl>
  </li>
</template>

<style scoped>
.instance {
  padding: 0.75rem 0;
  border-top: 1px solid var(--border-default-grey);
}

.instance__header {
  display: flex;
  align-items: center;
  justify-content: space-between;
  gap: 0.5rem;
}

.instance__name {
  overflow-wrap: anywhere;
  font-size: 0.875rem;
}

.instance__facts {
  display: grid;
  gap: 0.125rem;
  margin: 0.5rem 0 0;
  font-size: 0.8125rem;
}

.instance__facts div {
  display: flex;
  justify-content: space-between;
  gap: 1rem;
}

.instance__facts dt {
  color: var(--text-mention-grey);
}

.instance__facts dd {
  margin: 0;
  text-align: right;
}
</style>
