<script setup lang="ts">
import { computed, onMounted, ref, watch } from "vue";

import AppModal from "@/components/AppModal.vue";
import PageClassification from "@/components/dossiers/viewer/PageClassification.vue";
import { useDossierPageImage } from "@/composables/useDossierPageImage";
import { usePageClassifications } from "@/composables/usePageClassifications";
import type { DossierDocument } from "@/types/dossier";

// Un document du dossier page par page : son image à gauche, à droite le texte extrait — exactement ce que lisent la
// classification, l'extraction, les agents et le chat. Une page sans texte se voit ici.
const props = defineProps<{ dossierId: string; document: DossierDocument }>();
const emit = defineEmits<{ close: [] }>();

const index = ref(0);
const pages = computed(() => props.document.pages ?? []);
const page = computed(() => pages.value[Math.min(index.value, pages.value.length - 1)]);
const copied = ref(false);
watch(page, () => (copied.value = false));

const { url } = useDossierPageImage(
  () => props.dossierId,
  () => props.document.id,
  () => (page.value?.hasScreenshot ? page.value.id : undefined),
);

const { labels, error: labelsError, load: loadLabels } = usePageClassifications(props.dossierId);
onMounted(() => loadLabels(props.document.id, pages.value));
const pageLabels = computed(() => labels.value?.get(page.value?.pageNumber ?? 0) ?? []);
const optionLabel = (p: { pageNumber: number; content: string }) => {
  const names = [...new Set((labels.value?.get(p.pageNumber) ?? []).map((l) => l.label))].join(", ");
  return `Page ${p.pageNumber}${names ? ` — ${names}` : ""}${p.content.trim() ? "" : " (sans texte)"}`;
};

const hasText = computed(() => !!page.value?.content.trim());
const emptyCount = computed(() => pages.value.filter((p) => !p.content.trim()).length);

async function copy() {
  await navigator.clipboard.writeText(page.value?.content ?? "");
  copied.value = true;
}

const actions = computed(() => [
  { label: copied.value ? "Copié" : "Copier le texte", disabled: !hasText.value, onClick: copy },
  { label: "Fermer", secondary: true, onClick: () => emit("close") },
]);
</script>

<template>
  <AppModal :opened="true" :title="document.name" icon="ri-file-text-line" size="xl" :actions="actions" @close="emit('close')">
    <p v-if="!page" class="dv__muted">Aucune page extraite pour ce document.</p>
    <template v-else>
      <nav class="dv__nav" aria-label="Pages du document">
        <DsfrButton label="Précédente" size="sm" tertiary :disabled="index === 0" @click="index -= 1" />
        <label class="dv__select">
          <span class="fr-sr-only">Page affichée</span>
          <select v-model.number="index" class="fr-select">
            <option v-for="(p, i) in pages" :key="p.id" :value="i">{{ optionLabel(p) }}</option>
          </select>
        </label>
        <span class="dv__muted">sur {{ pages.length }}</span>
        <DsfrButton label="Suivante" size="sm" tertiary :disabled="index >= pages.length - 1" @click="index += 1" />
      </nav>
      <PageClassification v-if="labels" :labels="pageLabels" />
      <p v-else-if="labelsError" class="dv__warning" role="alert">{{ labelsError }}</p>
      <p v-if="emptyCount" class="dv__warning" role="status">
        {{ emptyCount }} page(s) sans texte : les modèles ne peuvent rien y lire.
      </p>

      <div class="dv__body">
        <figure class="dv__image">
          <img v-if="page.hasScreenshot && url" :src="url" :alt="`Image de la page ${page.pageNumber}`" />
          <figcaption v-else class="dv__muted">{{ page.hasScreenshot ? "Chargement de l'image…" : "Pas d'image pour cette page." }}</figcaption>
        </figure>
        <section class="dv__text" aria-label="Texte extrait">
          <pre v-if="hasText">{{ page.content }}</pre>
          <p v-else class="dv__muted">Aucun texte extrait de cette page.</p>
        </section>
      </div>
    </template>
  </AppModal>
</template>

<style scoped>
.dv__nav {
  display: flex;
  flex-wrap: wrap;
  align-items: center;
  gap: 0.75rem;
  margin-bottom: 0.75rem;
}

.dv__select select {
  width: auto;
  margin: 0;
}

.dv__muted {
  margin: 0;
  font-size: 0.875rem;
  color: var(--text-mention-grey);
}

.dv__warning {
  margin: 0 0 0.75rem;
  font-size: 0.875rem;
  color: var(--text-default-warning);
}

.dv__body {
  display: grid;
  grid-template-columns: repeat(auto-fit, minmax(18rem, 1fr));
  gap: 1rem;
}

.dv__image,
.dv__text {
  /* La fenêtre doit tenir avec son titre, la navigation et ses boutons : les colonnes défilent, pas elle. */
  max-height: max(12rem, calc(100vh - 36rem));
  margin: 0;
  overflow: auto;
  border: 1px solid var(--border-default-grey);
  border-radius: 0.5rem;
  padding: 0.5rem;
}

.dv__image img {
  display: block;
  width: 100%;
}

.dv__text pre {
  margin: 0;
  white-space: pre-wrap;
  overflow-wrap: anywhere;
  font-size: 0.8125rem;
}
</style>
