<script setup lang="ts">
import { computed, nextTick, onBeforeUnmount, onMounted, ref, watch } from "vue";

import type { ResultVersion } from "@/composables/useViewerValidation";

// Les actions sur le résultat choisi : valider, corriger (saisie adaptée au type), rejeter, historique et restauration.
export type ValueType = "texte" | "date" | "nombre" | "booléen" | "identifiant" | "label";

const props = defineProps<{
  /** Identifie le résultat : en changer referme la saisie et l'historique. */
  resultId: string;
  value: string;
  type: ValueType;
  options?: string[];
  state: string;
  /** Faux pour un résultat ajouté à la main : il n'a pas de prédiction à juger, seulement son historique. */
  decidable: boolean;
  /** Ajouté à la main : se corrige et se retire. */
  manual?: boolean;
  /** La page a une image sur laquelle redessiner la zone. */
  zoneEditable?: boolean;
  readOnly: boolean;
  busy: boolean;
  versions: ResultVersion[] | null;
  startCorrection: () => Promise<boolean>;
  correct: (value: string) => Promise<boolean>;
}>();
const emit = defineEmits<{ validate: []; reject: []; withdraw: []; cancel: []; history: []; restore: [versionId: string]; zone: [] }>();

const editing = ref(false);
const draft = ref("");
const showHistory = ref(false);
const choices = computed(() => (props.type === "booléen" ? ["oui", "non"] : props.type === "label" ? (props.options ?? []) : []));
// Un champ spécialisé afficherait vide une valeur qu'il ne sait pas lire (« 800 euros ») : saisie libre dans ce cas.
const inputType = computed(() => {
  if (props.type === "date" && /^(\d{4}-\d{2}-\d{2})?$/.test(props.value)) return "date";
  if (props.type === "nombre" && !Number.isNaN(Number(props.value))) return "number";
  return "text";
});

async function edit() {
  if (props.readOnly || !(props.decidable || props.manual) || editing.value || !(await props.startCorrection())) return;
  draft.value = props.value;
  editing.value = true;
}

function cancel() {
  if (!editing.value) return;
  editing.value = false;
  emit("cancel");
}

async function save() {
  const value = String(draft.value).trim();
  // Un refus (modifié entre-temps, figé, verrouillé) garde la saisie à l'écran.
  if (value && (await props.correct(value))) editing.value = false;
}

function toggleHistory() {
  showHistory.value = !showHistory.value;
  if (showHistory.value) emit("history");
}

watch(
  () => props.resultId,
  () => {
    cancel();
    showHistory.value = false;
  },
);
onBeforeUnmount(cancel);
defineExpose({ edit });

// Dans le panneau étroit, ce qui s'ouvre (actions, saisie, historique) doit venir à l'écran.
const root = ref<HTMLElement | null>(null);
async function reveal() {
  await nextTick();
  root.value?.scrollIntoView?.({ block: "nearest" });
}
onMounted(reveal);
watch([editing, showHistory, () => props.versions], reveal);

const dateTime = (iso: string) => new Date(iso).toLocaleString("fr-FR", { dateStyle: "short", timeStyle: "short" });
</script>

<template>
  <div ref="root" class="ra">
    <form v-if="editing" class="ra__form" @submit.prevent="save">
      <label class="fr-sr-only" for="ra-value">Nouvelle valeur</label>
      <select v-if="choices.length" id="ra-value" v-model="draft" class="fr-select">
        <option v-for="choice in choices" :key="choice" :value="choice">{{ choice }}</option>
      </select>
      <input v-else id="ra-value" v-model="draft" class="fr-input" :type="inputType" :step="inputType === 'number' ? 'any' : undefined" />
      <button type="submit" class="ra__button ra__button--primary" :disabled="busy">Enregistrer</button>
      <button type="button" class="ra__button" @click="cancel">Annuler</button>
    </form>
    <div v-else class="ra__row">
      <template v-if="!readOnly && decidable">
        <button type="button" class="ra__button" :disabled="busy || state === 'validé'" aria-keyshortcuts="v" @click="emit('validate')">Valider</button>
        <button type="button" class="ra__button" :disabled="busy" aria-keyshortcuts="c" @click="edit">Corriger</button>
        <button type="button" class="ra__button" :disabled="busy || state === 'rejeté'" aria-keyshortcuts="r" @click="emit('reject')">Rejeter</button>
        <button v-if="zoneEditable" type="button" class="ra__button" :disabled="busy" @click="emit('zone')">Corriger la zone</button>
      </template>
      <template v-if="!readOnly && manual">
        <button type="button" class="ra__button" :disabled="busy" aria-keyshortcuts="c" @click="edit">Corriger</button>
        <button type="button" class="ra__button" :disabled="busy || state === 'rejeté'" @click="emit('withdraw')">Retirer</button>
      </template>
      <button type="button" class="ra__button" :aria-expanded="showHistory" @click="toggleHistory">Historique</button>
    </div>

    <ol v-if="showHistory && versions" class="ra__history" aria-label="Historique du résultat">
      <li v-for="(version, index) in [...versions].reverse()" :key="version.id">
        <span><strong>{{ version.value }}</strong> · {{ version.author }}<template v-if="version.decision"> · {{ version.decision }}</template><template v-if="version.zone"> · zone redessinée</template> · {{ dateTime(version.createdAt) }}</span>
        <button v-if="index > 0 && !readOnly" type="button" class="ra__button" :disabled="busy" @click="emit('restore', version.id)">Restaurer</button>
      </li>
    </ol>
  </div>
</template>

<style scoped>
.ra {
  margin: 0 0 0.5rem;
}

.ra__row,
.ra__form {
  display: flex;
  flex-wrap: wrap;
  align-items: center;
  gap: 0.375rem;
}

.ra__form .fr-input,
.ra__form .fr-select {
  width: auto;
  flex: 1;
  margin: 0;
}

.ra__button {
  padding: 0.25rem 0.75rem;
  font-size: 0.8125rem;
  border: 1px solid var(--border-default-grey);
  border-radius: 999px;
}

.ra__button--primary {
  color: var(--text-inverted-blue-france);
  background: var(--background-action-high-blue-france);
}

.ra__button:disabled {
  opacity: 0.5;
}

.ra__history {
  margin: 0.5rem 0 0;
  padding: 0;
  list-style: none;
  font-size: 0.8125rem;
}

.ra__history li {
  display: flex;
  justify-content: space-between;
  align-items: center;
  gap: 0.5rem;
  padding: 0.25rem 0;
  border-top: 1px solid var(--border-default-grey);
}
</style>
