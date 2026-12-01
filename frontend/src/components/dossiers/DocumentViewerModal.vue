<script setup lang="ts">
import { computed, nextTick, onMounted, ref, watch } from "vue";

import AppModal from "@/components/AppModal.vue";
import AddValueForm from "@/components/dossiers/viewer/AddValueForm.vue";
import ExtractionPageViewer from "@/components/dossiers/extraction/ExtractionPageViewer.vue";
import PageEntities from "@/components/dossiers/viewer/PageEntities.vue";
import PageText from "@/components/dossiers/viewer/PageText.vue";
import PageVerification from "@/components/dossiers/viewer/PageVerification.vue";
import ExampleMatch from "@/components/dossiers/viewer/ExampleMatch.vue";
import PageClassification from "@/components/dossiers/viewer/PageClassification.vue";
import ResultActions, { type ValueType } from "@/components/dossiers/viewer/ResultActions.vue";
import ZoneEditor from "@/components/dossiers/viewer/ZoneEditor.vue";
import { type GroupedDefinition, objectChoices } from "@/composables/annotationObjects";
import { useAskedZones } from "@/composables/useAskedZones";
import { useDossierPageImage } from "@/composables/useDossierPageImage";
import { useDossiers } from "@/composables/useDossiers";
import type { Selected } from "@/composables/textSegments";
import { usePageClassifications } from "@/composables/usePageClassifications";
import { usePermissions } from "@/composables/usePermissions";
import { useVerifiedPages } from "@/composables/useVerifiedPages";
import { useViewerValidation, type Decidable, type Rect, type ResultVersion } from "@/composables/useViewerValidation";
import { entitiesOfPage, type PageEntity } from "@/composables/viewerEntities";
import type { DossierDocument } from "@/types/dossier";
import { apiFetch } from "@/utils/api";

// Un document du dossier page par page : son image à gauche, à droite le texte extrait — exactement ce que lisent la
// classification, l'extraction, les agents et le chat. Une page sans texte se voit ici.
// `initialPage` : numéro de la page à montrer d'abord (liseuse ouverte par l'adresse).
const props = defineProps<{ dossierId: string; document: DossierDocument; analyseId?: string; initialPage?: number }>();
const emit = defineEmits<{ close: [] }>();

const pages = computed(() => props.document.pages ?? []);
const startAt = pages.value.findIndex((p) => p.pageNumber === props.initialPage);
const index = ref(Math.max(0, startAt));
const missingPage = props.initialPage !== undefined && startAt < 0;
const page = computed(() => pages.value[Math.min(index.value, pages.value.length - 1)]);
const copied = ref(false);
watch(page, () => (copied.value = false));

const { url } = useDossierPageImage(
  () => props.dossierId,
  () => props.document.id,
  () => (page.value?.hasScreenshot ? page.value.id : undefined),
);

const { labels, elements, analysis, error: labelsError, load: loadLabels } = usePageClassifications(props.dossierId);
const { zones: askedZones, load: loadAskedZones } = useAskedZones(props.dossierId);
onMounted(() => {
  void loadLabels(props.document.id, pages.value);
  void loadAskedZones();
});
const pageLabels = computed(() => labels.value?.get(page.value?.pageNumber ?? 0) ?? []);
const optionLabel = (p: { id: string; pageNumber: number; content: string }) => {
  const names = [...new Set((labels.value?.get(p.pageNumber) ?? []).map((l) => l.label))].join(", ");
  const done = verification.verified.value.has(p.id)
    ? "✓ "
    : verification.stale.value.has(p.id)
      ? "(à revérifier) "
      : "";
  return `${done}Page ${p.pageNumber}${names ? ` — ${names}` : ""}${p.content.trim() ? "" : " (sans texte)"}`;
};

const verification = useVerifiedPages(props.dossierId);
onMounted(verification.load);
const entities = computed(() => (page.value ? entitiesOfPage(page.value, props.document.id, elements.value) : []));
const zones = computed(() => entities.value.map((entity, i) => ({ label: String(i + 1), boxes: entity.boxes })));
const showZones = ref(true);
// Une valeur survolée, ou toutes celles d'un objet.
const hovered = ref<number | number[] | null>(null);
const selectedId = ref<string | null>(null);
const selected = computed({
  get: () => {
    const at = entities.value.findIndex((e) => e.id === selectedId.value);
    return at < 0 ? null : at;
  },
  set: (at: number | null) => {
    selectedId.value = at === null ? null : (entities.value[at]?.id ?? null);
    if (at !== null) selectedLabelId.value = null;
  },
});
const selectedLabelId = ref<string | null>(null);
function selectLabel(id: string | null) {
  selectedLabelId.value = id;
  if (id) selectedId.value = null;
}
const active = computed(() => hovered.value ?? selected.value);
// Le panneau de droite : les valeurs de la page quand elle en a, sinon son texte ; un choix explicite reste.
const chosenPanel = ref<"values" | "text" | null>(null);
const panel = computed(() => chosenPanel.value ?? (entities.value.length ? "values" : "text"));
watch(
  () => page.value?.id,
  () => ((hovered.value = null), (selectedId.value = null), (selectedLabelId.value = null)),
);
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

// --- Décider : valider, corriger, rejeter (droit « valider », analyse non figée) ---
const { can } = usePermissions("dossiers", () => props.dossierId);
const readOnly = computed(() => !can("dossier.validate") || !!analysis.value?.frozen);
const validation = useViewerValidation(props.dossierId, () => props.document.id, () => analysis.value?.id);

// Les labels et les types d'entités de l'analyse, pour proposer la bonne saisie.
const labelNames = ref<string[]>([]);
const labelDefinitions = ref<{ id: string; name: string }[]>([]);
const entityDefinitions = ref<GroupedDefinition[]>([]);
const entityTypes = ref<Record<string, ValueType>>({});
onMounted(async () => {
  if (!props.analyseId) return;
  try {
    const definition = await apiFetch<any>(`/api/analyses/${props.analyseId}`);
    labelDefinitions.value = definition.classification.labels.map((l: any) => ({ id: l.id, name: l.name }));
    labelNames.value = labelDefinitions.value.map((l) => l.name);
    const single = new Set(
      (definition.extraction.groups ?? []).filter((g: any) => g.cardinality === "unique").map((g: any) => g.name),
    );
    entityDefinitions.value = definition.extraction.entities.map((e: any) => ({
      id: e.id,
      name: e.name,
      group: e.group,
      single: single.has(e.group),
    }));
    entityTypes.value = Object.fromEntries(definition.extraction.entities.map((e: any) => [e.name, e.type]));
  } catch {
    // Analyse non visible : la correction reste en saisie libre.
  }
});

const selectedLabel = computed(() => pageLabels.value.find((l) => l.id === selectedLabelId.value) ?? null);
const selectedEntity = computed<PageEntity | null>(() => (selected.value === null ? null : entities.value[selected.value]));
const labelTarget = computed(() =>
  selectedLabel.value
    ? { predictionId: selectedLabel.value.predictionId, elementId: selectedLabel.value.id, versionId: selectedLabel.value.versionId, pageId: page.value!.id }
    : null,
);
const entityTarget = (entity: PageEntity) => ({
  predictionId: entity.predictionId,
  elementId: entity.elementId ?? "",
  versionId: entity.versionId,
  pageId: page.value!.id,
});
const currentTarget = (): Decidable | null => labelTarget.value ?? (selectedEntity.value ? entityTarget(selectedEntity.value) : null);

const versions = ref<ResultVersion[] | null>(null);
watch([selectedId, selectedLabelId], () => ((versions.value = null), (validation.error.value = "")));
async function loadHistory() {
  const elementId = currentTarget()?.elementId;
  try {
    versions.value = elementId ? await validation.versions(elementId) : [];
  } catch {
    versions.value = [];
  }
}

async function after(done: Promise<boolean>): Promise<boolean> {
  const ok = await done;
  // Relu aussi après un refus : on montre ce que l'autre personne a décidé.
  await loadLabels(props.document.id, pages.value);
  if (ok && versions.value) await loadHistory();
  return ok;
}
const decide = (status: "validé" | "corrigé" | "rejeté", value?: string) => {
  const target = currentTarget();
  return target?.predictionId && !readOnly.value ? after(validation.decide(target, status, value)) : Promise.resolve(false);
};
/** Valider d'un geste les valeurs non jugées d'un objet, sur la page affichée : celles qu'on a sous les yeux. */
async function validateObject(indexes: number[]) {
  if (readOnly.value || validation.busy.value) return;
  const targets = indexes.map((index) => entities.value[index]).filter((e) => e?.predictionId).map(entityTarget);
  let ok = true;
  for (const target of targets) {
    // Au premier refus on s'arrête : l'erreur reste à l'écran, ce qui est validé le reste.
    ok = await validation.decide(target, "validé");
    if (!ok) break;
  }
  await loadLabels(props.document.id, pages.value);
}
const startCorrection = () => {
  const elementId = currentTarget()?.elementId;
  return elementId ? validation.lock(elementId) : Promise.resolve(true);
};
const cancelCorrection = () => {
  const elementId = currentTarget()?.elementId;
  if (elementId) void validation.unlock(elementId);
};
const restore = (versionId: string) => {
  const elementId = currentTarget()?.elementId;
  if (elementId) void after(validation.restore(elementId, versionId));
};

// --- Annoter : ajouter une valeur que le modèle a manquée (droit de modifier le dossier) ---
const canAnnotate = computed(
  () => can("dossier.edit") && !!analysis.value && !analysis.value.frozen && entityDefinitions.value.length > 0,
);
const { fetchDossier } = useDossiers();
const addingObjects = computed(() => objectChoices(entityDefinitions.value, elements.value, props.document.id));
const adding = ref<{ passage?: { start: number; end: number }; value: string; zone?: Rect } | null>(null);
const textSelection = ref<Selected | null>(null);
function startAdding(selection: Selected | null = null) {
  if (!canAnnotate.value) return;
  selectedId.value = null;
  selectedLabelId.value = null;
  adding.value = selection
    ? { passage: { start: selection.start, end: selection.end }, value: selection.text }
    : { value: "" };
  chosenPanel.value = "values";
  textSelection.value = null;
}
async function saveAnnotation(definitionId: string, value: string, object?: number) {
  const draft = adding.value;
  if (!draft || validation.busy.value) return;
  const saved = await validation.annotate({ definitionId, value, object, pageId: page.value!.id, passage: draft.passage, zone: draft.zone });
  if (!saved) return; // la saisie reste
  adding.value = null;
  // La zone créée fait partie de la page : on relit le dossier puis l'analyse.
  await fetchDossier(props.dossierId).catch(() => undefined);
  await loadLabels(props.document.id, pages.value);
}
watch(
  () => page.value?.id,
  () => ((adding.value = null), (textSelection.value = null)),
);
const reviseSelected = (value: string, reason: string, status?: "rejeté", field: "value" | "label" = "value") => {
  const target = currentTarget();
  const allowed = field === "label" ? canClassify.value : canAnnotate.value;
  return target?.elementId && allowed ? after(validation.revise(target, value, reason, status, field)) : Promise.resolve(false);
};

// Classer la page à la main : les labels de l'analyse qu'elle n'a pas déjà.
const canClassify = computed(() => can("dossier.edit") && !!analysis.value && !analysis.value.frozen);
const freeLabels = computed(() =>
  labelDefinitions.value.filter((d) => !pageLabels.value.some((l) => l.label === d.name && l.state !== "rejeté")),
);
async function classifyPage(event: Event) {
  const select = event.target as HTMLSelectElement;
  const label = freeLabels.value.find((l) => l.id === select.value);
  select.value = "";
  if (label && canClassify.value && !validation.busy.value) await after(validation.classify(label, page.value!.id));
}

// --- Redessiner la zone d'une valeur, directement sur l'image ---
const drawing = ref<Rect | null>(null);
// Le tracé sert à corriger la zone d'un résultat, ou à situer une valeur qu'on ajoute.
const drawingNew = ref(false);
function startNewZone() {
  drawingNew.value = true;
  drawing.value = adding.value?.zone ? { ...adding.value.zone } : { xMin: 0.35, yMin: 0.45, xMax: 0.65, yMax: 0.5 };
}
async function startZone(entity: PageEntity) {
  if (readOnly.value || !(await startCorrection())) return;
  const box = entity.boxes[0];
  drawing.value = box ? { ...box } : { xMin: 0.35, yMin: 0.45, xMax: 0.65, yMax: 0.5 };
}
function cancelZone() {
  if (!drawing.value) return;
  drawing.value = null;
  if (!drawingNew.value) cancelCorrection();
  drawingNew.value = false;
}
async function saveZone() {
  if (drawingNew.value) {
    if (adding.value && drawing.value) adding.value = { ...adding.value, zone: drawing.value };
    drawing.value = null;
    drawingNew.value = false;
    return;
  }
  const target = currentTarget();
  const zone = drawing.value;
  if (!target?.predictionId || !zone || validation.busy.value) return;
  // Un refus garde le tracé à l'écran.
  if (await after(validation.decide(target, "corrigé", undefined, zone))) drawing.value = null;
}
watch([selectedId, () => page.value?.id], cancelZone);

// Ce qui reste à vérifier : les résultats du modèle sur lesquels personne n'a décidé, dans l'ordre des pages.
const pending = computed(() =>
  pages.value.flatMap((p, pageIndex) => [
    ...(labels.value?.get(p.pageNumber) ?? [])
      .filter((l) => l.state === "modèle" && l.predictionId)
      .map((l) => ({ pageIndex, label: l.id, entity: null as string | null })),
    ...entitiesOfPage(p, props.document.id, elements.value)
      .filter((e) => e.state === "modèle" && e.predictionId)
      .map((e) => ({ pageIndex, label: null as string | null, entity: e.id })),
  ]),
);
// --- Pages vérifiées en entier ---
const pendingOnPage = (pageIndex: number) => pending.value.filter((item) => item.pageIndex === pageIndex).length;
// En bloc, seulement des pages jamais marquées : une page à revérifier se relit pour ce qui a changé.
const markable = computed(() =>
  analysis.value
    ? pages.value.filter(
        (p, i) =>
          !verification.verified.value.has(p.id) && !verification.stale.value.has(p.id) && !pendingOnPage(i),
      )
    : [],
);
const staleCount = computed(() => pages.value.filter((p) => verification.stale.value.has(p.id)).length);
const verifiedCount = computed(() => pages.value.filter((p) => verification.verified.value.has(p.id)).length);

async function nextToReview() {
  const current = selectedLabelId.value ?? selectedId.value;
  const at = pending.value.findIndex((item) => (item.label ?? item.entity) === current);
  const next = pending.value[at + 1] ?? pending.value.find((item) => item.pageIndex >= index.value) ?? pending.value[0];
  if (!next) return;
  index.value = next.pageIndex;
  await nextTick();
  selectedLabelId.value = next.label;
  selectedId.value = next.entity;
  if (next.entity) chosenPanel.value = "values";
}

const entityActions = ref<InstanceType<typeof ResultActions> | null>(null);
const labelActions = ref<InstanceType<typeof ResultActions> | null>(null);
function onKey(event: KeyboardEvent) {
  const target = event.target as HTMLElement;
  if (event.ctrlKey || event.metaKey || event.altKey || ["INPUT", "SELECT", "TEXTAREA"].includes(target.tagName)) return;
  if (event.key === "n") void nextToReview();
  else if (event.key === "v") void decide("validé");
  else if (event.key === "r") void decide("rejeté");
  else if (event.key === "c") {
    event.preventDefault();
    void (selectedLabel.value ? labelActions.value : entityActions.value)?.edit();
  }
}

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
    <div v-else class="dv" @keydown="onKey">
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
        <button v-if="!readOnly && pending.length" type="button" class="dv__review" aria-keyshortcuts="n" @click="nextToReview">
          Suivant à vérifier ({{ pending.length }})
        </button>
        <label v-if="zones.some((z) => z.boxes.length)" class="dv__toggle">
          <input v-model="showZones" type="checkbox" /> Afficher les zones
        </label>
        <label v-if="pageAsked.length" class="dv__toggle">
          <input v-model="showAsked" type="checkbox" /> Zones demandées
        </label>
      </nav>
      <PageVerification
        v-if="analysis && !readOnly"
        :verified="verification.verified.value.has(page.id)"
        :stale="verification.stale.value.get(page.id)"
        :to-redo="staleCount"
        :pending="pendingOnPage(index)"
        :done="verifiedCount"
        :total="pages.length"
        :markable="markable.length > 1 ? markable.length : 0"
        :busy="verification.busy.value"
        @toggle="verification.set([page.id], $event)"
        @all="verification.set(markable.map((p) => p.id), true)"
      />
      <p v-if="missingPage" class="dv__warning" role="alert">La page {{ initialPage }} n'existe plus dans ce document.</p>
      <p v-if="verification.error.value" class="dv__warning" role="alert">{{ verification.error.value }}</p>
      <p v-if="analysis?.frozen" class="dv__muted">Analyse figée : les résultats sont en lecture seule.</p>
      <p v-if="validation.error.value" class="dv__warning" role="alert">{{ validation.error.value }}</p>
      <PageClassification v-if="labels" :labels="pageLabels" :selected="selectedLabelId" @select="selectLabel" />
      <label v-if="canClassify && freeLabels.length" class="dv__classify">
        <span class="fr-sr-only">Classer la page</span>
        <select class="fr-select" :disabled="validation.busy.value" @change="classifyPage">
          <option value="">{{ pageLabels.length ? "Ajouter un label…" : "Classer la page…" }}</option>
          <option v-for="label in freeLabels" :key="label.id" :value="label.id">{{ label.name }}</option>
        </select>
      </label>
      <ResultActions
        v-if="selectedLabel"
        ref="labelActions"
        :result-id="selectedLabel.id"
        :value="selectedLabel.label"
        type="label"
        :options="labelNames"
        :state="selectedLabel.state"
        :decidable="!!selectedLabel.predictionId"
        :manual="selectedLabel.manual"
        :read-only="selectedLabel.manual ? !canClassify : readOnly"
        :busy="validation.busy.value"
        :versions="versions"
        :start-correction="startCorrection"
        :correct="(value: string) => (selectedLabel?.manual ? reviseSelected(value, 'Corrigée depuis la liseuse', undefined, 'label') : decide('corrigé', value))"
        @validate="decide('validé')"
        @reject="decide('rejeté')"
        @withdraw="reviseSelected(selectedLabel.label, 'Retiré depuis la liseuse', 'rejeté', 'label')"
        @cancel="cancelCorrection"
        @history="loadHistory"
        @restore="restore"
      />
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
      <p v-if="labelsError" class="dv__warning" role="alert">{{ labelsError }}</p>
      <p v-if="emptyCount" class="dv__warning" role="status">
        {{ emptyCount }} page(s) sans texte : les modèles ne peuvent rien y lire.
      </p>

      <div class="dv__body">
        <figure class="dv__image">
          <div v-if="drawing" class="dv__drawing" role="status">
            Tracez la zone sur l'image.
            <button type="button" class="dv__review" :disabled="validation.busy.value" @click="saveZone">{{ drawingNew ? "Garder cette zone" : "Enregistrer la zone" }}</button>
            <button type="button" class="dv__review" @click="cancelZone">Annuler</button>
          </div>
          <ExtractionPageViewer
            v-if="page.hasScreenshot && url"
            :src="url"
            :alt="`Image de la page ${page.pageNumber}`"
            :groups="drawing || !showZones ? [] : zones"
            :active="showZones ? active : null"
            :asked="askedOverlay"
            @select="selectZone"
          >
            <ZoneEditor v-if="drawing" v-model="drawing" @save="saveZone" @cancel="cancelZone" />
          </ExtractionPageViewer>
          <figcaption v-else class="dv__muted">{{ page.hasScreenshot ? "Chargement de l'image…" : "Pas d'image pour cette page." }}</figcaption>
        </figure>
        <section class="dv__text" aria-label="Valeurs et texte de la page">
          <div class="dv__tabs" role="group" aria-label="Contenu affiché">
            <button type="button" :aria-pressed="panel === 'values'" @click="chosenPanel = 'values'">Valeurs ({{ entities.length }})</button>
            <button type="button" :aria-pressed="panel === 'text'" @click="chosenPanel = 'text'">Texte extrait</button>
          </div>
          <template v-if="panel === 'values' && canAnnotate">
            <AddValueForm
              v-if="adding"
              :entities="entityDefinitions"
              :objects="addingObjects"
              :initial-value="adding.value"
              :from-text="!!adding.passage"
              :has-zone="!!adding.zone"
              :zone-available="page.hasScreenshot && !!url"
              :busy="validation.busy.value"
              @save="saveAnnotation"
              @cancel="adding = null"
              @zone="startNewZone"
            />
            <button v-else type="button" class="dv__review dv__add" @click="startAdding()">Ajouter une valeur</button>
          </template>
          <button v-if="panel === 'text' && canAnnotate && textSelection" type="button" class="dv__review dv__add" @click="startAdding(textSelection)">
            Ajouter « {{ textSelection.text.length > 40 ? `${textSelection.text.slice(0, 40)}…` : textSelection.text }} » comme valeur
          </button>
          <PageEntities
            v-if="panel === 'values'"
            :entities="entities"
            :selected="selected"
            :can-validate="!readOnly"
            :busy="validation.busy.value"
            @hover="hovered = $event"
            @select="selected = $event"
            @validate="validateObject"
          >
            <template #actions="{ entity }">
              <ResultActions
                ref="entityActions"
                :result-id="entity.id"
                :value="entity.value"
                :type="entityTypes[entity.name] ?? 'texte'"
                :state="entity.state"
                :decidable="!!entity.predictionId"
                :manual="entity.manual"
                :zone-editable="!entity.manual && page.hasScreenshot && !!url"
                :read-only="entity.manual ? !canAnnotate : readOnly"
                :busy="validation.busy.value"
                :versions="versions"
                :start-correction="startCorrection"
                :correct="(value: string) => (entity.manual ? reviseSelected(value, 'Corrigée depuis la liseuse') : decide('corrigé', value))"
                @validate="decide('validé')"
                @reject="decide('rejeté')"
                @withdraw="reviseSelected(entity.value, 'Retirée depuis la liseuse', 'rejeté')"
                @cancel="cancelCorrection"
                @history="loadHistory"
                @restore="restore"
                @zone="startZone(entity)"
              />
            </template>
          </PageEntities>
          <template v-else>
            <PageText v-if="hasText" :content="page.content" :ranges="ranges" :active="active" :selected="selected" @select="selected = $event" @selection="textSelection = $event" />
            <p v-else class="dv__muted">Aucun texte extrait de cette page.</p>
          </template>
        </section>
      </div>
    </div>
  </AppModal>
</template>

<style>
/* La liseuse occupe tout l'écran. La fenêtre est rendue hors du composant : on la vise par ce qu'elle contient. */
/* Le DSFR garde 10 % de marge au-dessus et en dessous de chaque fenêtre. */
.fr-modal:has(.dv)::before,
.fr-modal:has(.dv)::after {
  content: none;
}

.fr-modal:has(.dv) > .fr-container {
  max-width: 100%;
  height: 100vh;
  height: 100dvh;
  max-height: none;
  padding: 0;
}

.fr-modal:has(.dv) .fr-grid-row > [class*="fr-col"] {
  flex: 0 0 100%;
  max-width: 100%;
  width: 100%;
}

.fr-modal:has(.dv) .fr-modal__body {
  display: flex;
  flex-direction: column;
  height: 100vh;
  height: 100dvh;
  max-height: none;
}

.fr-modal:has(.dv) .fr-modal__content {
  display: flex;
  flex-direction: column;
  flex: 1;
  min-height: 0;
}

/* La fenêtre enveloppe le contenu dans un bloc sans classe : il transmet la hauteur. */
.fr-modal:has(.dv) .fr-modal__content > div:has(> .dv),
.fr-modal:has(.dv) .dv {
  display: flex;
  flex-direction: column;
  flex: 1;
  min-height: 0;
}

/* Le titre n'a pas besoin de la place d'un titre de page. */
.fr-modal:has(.dv) .fr-modal__title {
  margin-bottom: 0.75rem;
  font-size: 1.125rem;
}
</style>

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
  flex: 1;
  min-height: 16rem;
  grid-template-columns: repeat(auto-fit, minmax(18rem, 1fr));
  grid-auto-rows: minmax(0, 1fr);
  gap: 1rem;
}

.dv__image,
.dv__text {
  /* Les colonnes prennent la hauteur restante et défilent, pas la fenêtre. */
  min-height: 0;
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

.dv__review {
  padding: 0.25rem 0.875rem;
  font-size: 0.8125rem;
  border: 1px solid var(--border-action-high-blue-france);
  border-radius: 999px;
  color: var(--text-action-high-blue-france);
}

.dv__drawing {
  /* Reste en vue quand on fait défiler l'image pour atteindre l'endroit à encadrer. */
  position: sticky;
  top: -0.5rem;
  z-index: 4;
  padding: 0.5rem 0;
  background: var(--background-default-grey);
  display: flex;
  flex-wrap: wrap;
  align-items: center;
  gap: 0.5rem;
  margin-bottom: 0.5rem;
  font-size: 0.8125rem;
  text-align: left;
}

.dv__classify {
  display: inline-block;
  margin-bottom: 0.5rem;
}

.dv__classify .fr-select {
  width: auto;
  margin: 0;
  font-size: 0.8125rem;
}

.dv__add {
  display: block;
  margin-bottom: 0.5rem;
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
