<script setup lang="ts">
import CapabilityNotice from "@/components/CapabilityNotice.vue";
import { computed, nextTick, ref, useId, useTemplateRef, watch } from "vue";

import AppModal from "@/components/AppModal.vue";
import GroupPicker from "@/components/access/GroupPicker.vue";
import DocumentFileList from "@/components/dossiers/DocumentFileList.vue";
import SourcePicker from "@/components/dossiers/SourcePicker.vue";
import { fetchAnalyseSources, resolveSourceChoice } from "@/composables/useDocumentSources";
import { useAnalyses } from "@/composables/useAnalyses";
import { useDossierAccess } from "@/composables/useDossierAccess";
import { useDossiers } from "@/composables/useDossiers";
import { useSelectedFiles } from "@/composables/useSelectedFiles";
import { VISIBILITY_HINTS, VISIBILITY_LABELS, type Visibility } from "@/types/access";
import { NO_SOURCE, type DocumentSource, type SourceChoice } from "@/types/documentSource";
import { scrollIntoViewSoft } from "@/utils/scroll";

const opened = defineModel<boolean>("opened", { default: false });
const emit = defineEmits<{ created: [] }>();

const { list: analyses, fetchList: fetchAnalyses } = useAnalyses();
const { create, addDocuments } = useDossiers();
const { myGroups, refreshGroups } = useDossierAccess();

// Un nouveau dossier est personnel par défaut. Restreint (#177), il faut au moins un des groupes de l'utilisateur,
// sinon le créateur lui-même ne pourrait plus l'ouvrir (le serveur le refuse aussi).
const visibility = ref<Visibility>("personal");
const accessGroups = ref<string[]>([]);
const accessInvalid = computed(() => visibility.value === "restricted" && accessGroups.value.length === 0);
const accessChoices: { value: Visibility; label: string; hint: string }[] = [
  { value: "personal", label: "Moi uniquement", hint: "Vous seul (et les administrateurs). Vous pourrez l'ouvrir ensuite." },
  { value: "restricted", label: "Des groupes", hint: VISIBILITY_HINTS.restricted },
  { value: "analyse", label: VISIBILITY_LABELS.analyse, hint: VISIBILITY_HINTS.analyse },
];
// L'erreur « au moins un groupe » ne s'affiche qu'après une action sur les cases (pas dès l'ouverture).
const accessTouched = ref(false);

const analyseOptions = computed(() => analyses.value.map((analyse) => ({ value: analyse.id, text: analyse.name })));

const name = ref("");
const analyseId = ref<string | undefined>(undefined);
const aRanger = ref(false);
const {
  files,
  message: filesMessage,
  error: filesError,
  reset: resetFiles,
  add: addFiles,
  remove: removeFile,
} = useSelectedFiles();
// Source des fichiers : celles de l'analyse choisie ; un dossier « à ranger » n'en a pas encore (on peut en créer une).
const sources = ref<DocumentSource[]>([]);
const sourceChoice = ref<SourceChoice>(NO_SOURCE);

// Ids qui relient chaque titre de section à son groupe (aria-labelledby), et ids des champs de la section Documents.
const infoTitleId = useId();
const accessTitleId = useId();
const docsTitleId = useId();
const fileUploadId = useId();
const sourceFieldId = useId();

// Blocs qui apparaissent sous un interrupteur ou sous le champ de dépôt : on les amène dans la zone visible.
const analyseBlock = useTemplateRef<HTMLElement>("analyseBlock");
const groupsBlock = useTemplateRef<HTMLElement>("groupsBlock");
const filesSummary = useTemplateRef<HTMLElement>("filesSummary");

// Zone d'annonce pour les lecteurs d'écran : dit ce qui apparaît ou disparaît quand on agit sur un interrupteur ou
// sur le dépôt de fichiers. Alimentée par les actions de l'utilisateur (pas par des watchers) pour ne rien annoncer
// quand la pop-up remet ses valeurs à zéro à l'ouverture.
const status = ref("");

async function onARangerChange(value: boolean) {
  status.value = value ? "Choix de l'analyse masqué." : "Choix de l'analyse affiché.";
  if (!value) {
    await nextTick();
    scrollIntoViewSoft(analyseBlock.value);
  }
}

async function onVisibilityChange(value: Visibility) {
  const restricted = value === "restricted";
  status.value = restricted ? "Liste des groupes affichée." : "Liste des groupes masquée.";
  if (restricted) {
    await nextTick();
    scrollIntoViewSoft(groupsBlock.value);
  }
}

watch(opened, async (isOpened) => {
  if (isOpened) {
    name.value = "";
    resetFiles();
    status.value = "";
    accessTouched.value = false;
    sourceChoice.value = NO_SOURCE;
    aRanger.value = false;
    visibility.value = "personal";
    await refreshGroups();
    accessGroups.value = myGroups.value.length === 1 ? [...myGroups.value] : [];
    // La liste par défaut (useAnalyses) est paginée pour l'affichage ;
    // ce select doit lister toutes les analyses disponibles, donc on
    // recharge avec la taille de page maximale plutôt que de dépendre de
    // la page actuellement affichée sur AnalysesPage.
    await fetchAnalyses(1, 100);
    analyseId.value = analyses.value[0]?.id;
  }
});

watch([analyseId, aRanger], async () => {
  sourceChoice.value = NO_SOURCE;
  sources.value = !aRanger.value && analyseId.value ? await fetchAnalyseSources(analyseId.value).catch(() => []) : [];
});

async function onFilesSelected(fileList: FileList) {
  const hadFiles = files.value.length > 0;
  addFiles(fileList);
  if (!hadFiles && files.value.length > 0) status.value = "Choix de la source des fichiers affiché.";
  await nextTick();
  scrollIntoViewSoft(filesSummary.value);
}

function onRemoveFile(index: number) {
  removeFile(index);
  if (files.value.length === 0) status.value = "Choix de la source des fichiers masqué.";
}

async function submit() {
  if (!name.value.trim()) return;
  if (!aRanger.value && !analyseId.value) return;
  if (accessInvalid.value) return;
  const dossier = await create(name.value.trim(), aRanger.value ? undefined : analyseId.value, {
    visibility: visibility.value,
    groups: accessGroups.value,
  });
  if (files.value.length > 0) {
    const sourceId = await resolveSourceChoice(dossier.id, sourceChoice.value);
    await addDocuments(dossier.id, files.value, sourceId);
  }
  opened.value = false;
  emit("created");
}
</script>

<template>
  <AppModal
    :opened="opened"
    :close-on-backdrop="false"
    @close="opened = false"
    title="Créer un dossier"
    size="lg"
    :actions="[
      { label: 'Annuler', secondary: true, onClick: () => (opened = false) },
      { label: 'Créer', onClick: submit, disabled: !name.trim() || (!aRanger && !analyseId) || accessInvalid },
    ]"
  >
    <p class="fr-text--sm fr-mb-3w">
      Les champs marqués d'un astérisque (<span class="fr-text--bold">*</span>) sont obligatoires.
    </p>

    <!-- Section 1 : quel dossier ? -->
    <div role="group" :aria-labelledby="infoTitleId" class="fr-mb-3w">
      <h2 :id="infoTitleId" class="fr-h5 fr-mb-2w">Informations du dossier</h2>

      <div class="fr-mb-2w">
        <DsfrInput v-model="name" label="Nom du dossier" label-visible required />
      </div>
      <div class="fr-mb-2w">
        <DsfrToggleSwitch
          v-model="aRanger"
          label="Dossier à ranger (sans analyse)"
          hint="Crée le dossier sans analyse rattachée. Des suggestions d'analyse seront générées automatiquement à partir des résumés des documents."
          @update:model-value="onARangerChange"
        />
      </div>

      <div v-if="!aRanger" ref="analyseBlock">
        <DsfrSelect v-model="analyseId" label="Analyse" required :options="analyseOptions" />
      </div>
    </div>
    <hr class="fr-hr" aria-hidden="true" />

    <!-- Section 2 : qui peut le voir ? -->
    <div role="group" :aria-labelledby="accessTitleId" class="fr-mb-3w">
      <h2 :id="accessTitleId" class="fr-h5 fr-mb-2w">Accès</h2>

      <fieldset class="cdm__access">
        <legend class="fr-sr-only">Qui peut voir ce dossier ?</legend>
        <label v-for="choice in accessChoices" :key="choice.value" class="cdm__choice">
          <input v-model="visibility" type="radio" name="dossier-access" :value="choice.value" @change="onVisibilityChange(choice.value)" />
          <span>
            <strong>{{ choice.label }}</strong>
            <span class="cdm__hint">{{ choice.hint }}</span>
          </span>
        </label>
      </fieldset>
      <div v-if="visibility === 'restricted'" ref="groupsBlock">
        <GroupPicker
          v-model="accessGroups"
          :options="myGroups"
          legend="Groupes ayant accès"
          hint="Au moins un groupe, parmi les vôtres."
          required
          :error="accessInvalid && accessTouched ? 'Choisissez au moins un groupe.' : null"
          @update:model-value="accessTouched = true"
        />
      </div>
    </div>
    <hr class="fr-hr" aria-hidden="true" />

    <!-- Section 3 : quels documents ? -->
    <div role="group" :aria-labelledby="docsTitleId">
      <h2 :id="docsTitleId" class="fr-h5 fr-mb-2w">Documents (facultatif)</h2>

      <CapabilityNotice :capabilities="['text_extraction']" />
      <DsfrFileUpload
        :id="fileUploadId"
        label="Documents et images du dossier"
        hint="PDF, JPG ou PNG."
        accept=".pdf,image/*"
        :error="filesError"
        multiple
        @change="onFilesSelected"
      />
      <!-- Toujours rendu (même vide) : une zone role="status" créée en même temps que son texte n'est pas annoncée. -->
      <p ref="filesSummary" role="status" class="fr-text--sm fr-mb-0" :class="{ 'fr-mt-1w': filesMessage }">{{ filesMessage }}</p>

      <DocumentFileList :files="files" :focus-on-empty="fileUploadId" @remove="onRemoveFile" />

      <div v-if="files.length > 0" class="fr-mt-3w">
        <SourcePicker v-model="sourceChoice" :sources="sources" :id="sourceFieldId" />
      </div>
    </div>

    <p class="fr-sr-only" role="status">{{ status }}</p>
  </AppModal>
</template>

<style scoped>
.cdm__access {
  margin: 0 0 1rem;
  padding: 0;
  border: none;
}

.cdm__choice {
  display: flex;
  align-items: flex-start;
  gap: 0.625rem;
  padding: 0.5rem 0.75rem;
  margin-bottom: 0.5rem;
  border: 1px solid var(--border-default-grey);
  border-radius: 0.5rem;
  cursor: pointer;
}

.cdm__choice span {
  display: flex;
  flex-direction: column;
}

.cdm__hint {
  font-size: 0.8125rem;
  font-weight: 400;
  color: var(--text-mention-grey);
}
</style>
