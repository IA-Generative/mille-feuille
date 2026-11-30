<script setup lang="ts">
import { onBeforeUnmount, ref, watch } from "vue";

import { API_BASE_URL, apiFetch } from "@/utils/api";

// La page d'exemple que la classification à l'image a reconnue : son nom et sa vignette. L'exemple peut avoir été
// supprimé depuis, ou l'analyse ne pas être visible : on le dit, sans erreur.
const props = defineProps<{ analyseId: string; labelId: string; exampleId: string; pageNumber: number }>();

const name = ref("");
const preview = ref<string | null>(null);
const missing = ref(false);

function release() {
  if (preview.value) URL.revokeObjectURL(preview.value);
  preview.value = null;
}

let request = 0;
watch(
  () => [props.analyseId, props.labelId, props.exampleId, props.pageNumber],
  async () => {
    const mine = ++request;
    release();
    name.value = "";
    missing.value = false;
    const base = `/api/analyses/${props.analyseId}/classification/labels/${props.labelId}/examples`;
    try {
      const example = (await apiFetch<any[]>(base)).find((e) => e.id === props.exampleId);
      if (mine !== request) return;
      if (!example) {
        missing.value = true;
        return;
      }
      name.value = example.name;
      const response = await fetch(`${API_BASE_URL}${base}/${props.exampleId}/pages/${props.pageNumber}`, {
        credentials: "include",
      });
      if (response.ok) {
        const url = URL.createObjectURL(await response.blob());
        if (mine === request) preview.value = url;
        else URL.revokeObjectURL(url);
      }
    } catch {
      if (mine === request) missing.value = true;
    }
  },
  { immediate: true },
);
onBeforeUnmount(() => {
  request += 1;
  release();
});
</script>

<template>
  <p v-if="missing" class="em">Reconnue à l'image d'après un exemple qui n'est plus disponible.</p>
  <details v-else-if="name" class="em">
    <summary>Reconnue comme « {{ name }} », page {{ pageNumber }}</summary>
    <img v-if="preview" class="em__preview" :src="preview" :alt="`Page ${pageNumber} de l'exemple ${name}`" />
  </details>
</template>

<style scoped>
.em {
  /* La vignette flotte au-dessus de la page : l'ouvrir ne déplace pas le reste. */
  position: relative;
  margin: 0 0 0.5rem;
  font-size: 0.8125rem;
  color: var(--text-mention-grey);
}

.em__preview {
  position: absolute;
  z-index: 2;
  max-width: 18rem;
  max-height: 20rem;
  margin-top: 0.25rem;
  background: var(--background-default-grey);
  box-shadow: var(--overlap-shadow);
  border: 1px solid var(--border-default-grey);
  border-radius: 0.375rem;
}
</style>
