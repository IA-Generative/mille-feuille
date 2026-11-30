<script setup lang="ts">
import { computed, onMounted, ref, watch } from "vue";

import AppModal from "@/components/AppModal.vue";
import ExtractionPageViewer from "@/components/dossiers/extraction/ExtractionPageViewer.vue";
import PageEntities from "@/components/dossiers/viewer/PageEntities.vue";
import PageText from "@/components/dossiers/viewer/PageText.vue";
import ExampleMatch from "@/components/dossiers/viewer/ExampleMatch.vue";
import PageClassification from "@/components/dossiers/viewer/PageClassification.vue";
import { useAskedZones } from "@/composables/useAskedZones";
import { useDossierPageImage } from "@/composables/useDossierPageImage";
import { usePageClassifications } from "@/composables/usePageClassifications";
import { entitiesOfPage } from "@/composables/viewerEntities";
import type { DossierDocument } from "@/types/dossier";

// Un document du dossier page par page : son image à gauche, à droite le texte extrait — exactement ce que lisent la
// classification, l'extraction, les agents et le chat. Une page sans texte se voit ici.
const props = defineProps<{ dossierId: string; document: DossierDocument; analyseId?: string }>();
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

const { labels, elements, error: labelsError, load: loadLabels } = usePageClassifications(props.dossierId);
const { zones: askedZones, load: loadAskedZones } = useAskedZones(props.dossierId);
onMounted(() => {
  void loadLabels(props.document.id, pages.value);
  void loadAskedZones();
});
const pageLabels = computed(() => labels.value?.get(page.value?.pageNumber ?? 0) ?? []);
const optionLabel = (p: { pageNumber: number; content: string }) => {
  const names = [...new Set((labels.value?.get(p.pageNumber) ?? []).map((l) => l.label))].join(", ");
  return `Page ${p.pageNumber}${names ? ` — ${names}` : ""}${p.content.trim() ? "" : " (sans texte)"}`;
};

const entities = computed(() => (page.value ? entitiesOfPage(page.value, props.document.id, elements.value) : []));
const zones = computed(() => entities.value.map((entity, i) => ({ label: String(i + 1), boxes: entity.boxes })));
const showZones = ref(true);
const hovered = ref<number | null>(null);
const selected = ref<number | null>(null);
const active = computed(() => hovered.value ?? selected.value);
// Le panneau de droite : les valeurs de la page quand elle en a, sinon son texte ; un choix explicite reste.
const chosenPanel = ref<"values" | "text" | null>(null);
const panel = computed(() => chosenPanel.value ?? (entities.value.length ? "values" : "text"));
watch(page, () => ((hovered.value = null), (selected.value = null)));
const ranges = computed(() =>
  entities.value.flatMap((entity, index) => entity.passages.map((passage) => ({ ...passage, index }))),
);
// Une zone cliquée amène à la valeur ; si on lit le texte et qu'elle y a un passage, on y reste.
function selectZone(index: number) {
  selected.value = index;
  if (panel.value !== "text" || !entities.value[index]?.passages.length) chosenPanel.value = "values";
}

const examples = computed(() => pageLabels.value.flatMap((l) => (l.example ? [{ key: l.id, ...l.example }] : [])));
const showAsked = ref(false);
const pageAsked = computed(() => askedZones.value.filter((z) => z.pageId === page.value?.id));
const askedOverlay = computed(() =>
  showAsked.value ? pageAsked.value.map((z) => ({ label: `${z.name}${z.carried ? "" : " (telle que tracée)"}`, boxes: z.boxes })) : [],
);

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
        <label v-if="zones.some((z) => z.boxes.length)" class="dv__toggle">
          <input v-model="showZones" type="checkbox" /> Afficher les zones
        </label>
        <label v-if="pageAsked.length" class="dv__toggle">
          <input v-model="showAsked" type="checkbox" /> Zones demandées
        </label>
      </nav>
      <PageClassification v-if="labels" :labels="pageLabels" />
      <template v-if="analyseId">
        <ExampleMatch
          v-for="match in examples"
          :key="match.key"
          :analyse-id="analyseId"
          :label-id="match.labelId"
          :example-id="match.exampleId"
          :page-number="match.pageNumber"
        />
      </template>
      <p v-else-if="labelsError" class="dv__warning" role="alert">{{ labelsError }}</p>
      <p v-if="emptyCount" class="dv__warning" role="status">
        {{ emptyCount }} page(s) sans texte : les modèles ne peuvent rien y lire.
      </p>

      <div class="dv__body">
        <figure class="dv__image">
          <ExtractionPageViewer
            v-if="page.hasScreenshot && url"
            :src="url"
            :alt="`Image de la page ${page.pageNumber}`"
            :groups="showZones ? zones : []"
            :active="showZones ? active : null"
            :asked="askedOverlay"
            @select="selectZone"
          />
          <figcaption v-else class="dv__muted">{{ page.hasScreenshot ? "Chargement de l'image…" : "Pas d'image pour cette page." }}</figcaption>
        </figure>
        <section class="dv__text" aria-label="Valeurs et texte de la page">
          <div class="dv__tabs" role="group" aria-label="Contenu affiché">
            <button type="button" :aria-pressed="panel === 'values'" @click="chosenPanel = 'values'">Valeurs ({{ entities.length }})</button>
            <button type="button" :aria-pressed="panel === 'text'" @click="chosenPanel = 'text'">Texte extrait</button>
          </div>
          <PageEntities v-if="panel === 'values'" :entities="entities" :selected="selected" @hover="hovered = $event" @select="selected = $event" />
          <template v-else>
            <PageText v-if="hasText" :content="page.content" :ranges="ranges" :active="active" :selected="selected" @select="selected = $event" />
            <p v-else class="dv__muted">Aucun texte extrait de cette page.</p>
          </template>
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
  max-height: max(12rem, calc(100vh - 38rem));
  margin: 0;
  overflow: auto;
  border: 1px solid var(--border-default-grey);
  border-radius: 0.5rem;
  padding: 0.5rem;
}

.dv__image {
  text-align: center;
}

.dv__toggle ~ .dv__toggle {
  margin-left: 0;
}

.dv__toggle {
  display: flex;
  align-items: center;
  gap: 0.375rem;
  margin-left: auto;
  font-size: 0.875rem;
}

.dv__tabs {
  display: inline-flex;
  margin-bottom: 0.5rem;
  border: 1px solid var(--border-default-grey);
  border-radius: 999px;
}

.dv__tabs button {
  padding: 0.25rem 0.875rem;
  font-size: 0.8125rem;
  border-radius: 999px;
}

.dv__tabs button[aria-pressed="true"] {
  color: var(--text-inverted-blue-france);
  background: var(--background-action-high-blue-france);
}

</style>
