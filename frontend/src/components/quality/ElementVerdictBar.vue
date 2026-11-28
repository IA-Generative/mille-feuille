<script setup lang="ts">
/** Juger un résultat : juste, ou faux avec une raison. Chaque avis s'ajoute, rien n'est effacé. */
import { computed, ref } from "vue";

import { useElementVerdicts } from "@/composables/useElementVerdicts";
import { VERDICT_REASONS, type ElementVerdict, type VerdictReason } from "@/types/quality";
import { userMessage } from "@/utils/api";

const props = defineProps<{
  dossierId: string;
  analysisId: string;
  elementId: string;
  versionId: string;
  label: string;
  disabled?: boolean;
}>();

const { history, opinions, mine, give } = useElementVerdicts();
const own = computed(() => mine(props.elementId));
const others = computed(() => opinions(props.elementId).filter((v) => v !== own.value));
const all = computed(() => history(props.elementId));
const isTelling = ref(false);
const showHistory = ref(false);
const reason = ref<VerdictReason>("wrong_value");
const comment = ref("");
const announce = ref("");
const formId = computed(() => `verdict-${props.elementId}`);

const busy = ref(false);
const error = ref("");
const target = () => ({ dossierId: props.dossierId, analysisId: props.analysisId, elementId: props.elementId });

async function send(verdict: "correct" | "incorrect", done: string) {
  busy.value = true;
  error.value = "";
  try {
    await give(target(), verdict, verdict === "correct" ? null : reason.value, verdict === "correct" ? "" : comment.value);
    isTelling.value = false;
    comment.value = "";
    announce.value = done;
  } catch (failure) {
    error.value = userMessage(failure, "Votre avis n'a pas pu être enregistré.");
  } finally {
    busy.value = false;
  }
}

const markCorrect = () => send("correct", `${props.label} : jugé juste.`);
const submitIncorrect = () => send("incorrect", `${props.label} : jugé faux.`);

const summary = (v: ElementVerdict) => (v.verdict === "correct" ? "Juste" : `Faux · ${VERDICT_REASONS[v.reason ?? "other"]}`);
const when = (iso: string) => new Date(iso).toLocaleString("fr-FR", { dateStyle: "short", timeStyle: "short" });
const othersText = computed(() => {
  const right = others.value.filter((v) => v.verdict === "correct").length;
  const wrong = others.value.length - right;
  return [right && `${right} juste${right > 1 ? "s" : ""}`, wrong && `${wrong} faux`].filter(Boolean).join(", ");
});
</script>

<template>
  <div class="verdict">
    <div class="verdict__row">
      <span class="verdict__state">
        <template v-if="own">
          <VIcon :name="own.verdict === 'correct' ? 'ri-check-line' : 'ri-close-line'" scale="0.85" aria-hidden="true" />
          Votre avis : {{ summary(own) }}
        </template>
        <span v-else class="verdict__meta">Ce résultat est-il juste ?</span>
        <span v-if="others.length" class="verdict__meta">· autres avis : {{ othersText }}</span>
      </span>
      <span class="verdict__actions">
        <button type="button" class="fr-btn fr-btn--sm fr-btn--tertiary-no-outline" :disabled="disabled || busy" :aria-label="`Juste : ${label}`" @click="markCorrect">
          Juste
        </button>
        <button
          type="button"
          class="fr-btn fr-btn--sm fr-btn--tertiary-no-outline"
          :disabled="disabled || busy"
          :aria-expanded="isTelling"
          :aria-controls="formId"
          :aria-label="`Faux : ${label}`"
          @click="isTelling = !isTelling"
        >
          Faux
        </button>
        <button v-if="all.length" type="button" class="fr-link fr-text--sm" :aria-expanded="showHistory" @click="showHistory = !showHistory">
          Avis ({{ all.length }})
        </button>
      </span>
    </div>

    <form v-if="isTelling" :id="formId" class="verdict__form" @submit.prevent="submitIncorrect">
      <fieldset class="fr-fieldset verdict__reasons">
        <legend class="fr-text--sm fr-mb-1v">Pourquoi ?</legend>
        <div v-for="(text, value) in VERDICT_REASONS" :key="value" class="fr-radio-group fr-radio-group--sm">
          <input :id="`${formId}-${value}`" v-model="reason" type="radio" :name="`${formId}-reason`" :value="value" />
          <label class="fr-label" :for="`${formId}-${value}`">{{ text }}</label>
        </div>
      </fieldset>
      <label class="fr-label" :for="`${formId}-comment`">Commentaire (facultatif)</label>
      <input :id="`${formId}-comment`" v-model="comment" class="fr-input" type="text" maxlength="500" />
      <div class="verdict__actions">
        <button type="submit" class="fr-btn fr-btn--sm" :disabled="busy">Enregistrer</button>
        <button type="button" class="fr-btn fr-btn--sm fr-btn--secondary" @click="isTelling = false">Annuler</button>
      </div>
    </form>

    <ul v-if="showHistory" class="verdict__history">
      <li v-for="old in all" :key="old.id">
        {{ summary(old) }}<template v-if="old.comment"> — « {{ old.comment }} »</template>
        <span class="verdict__meta">{{ old.authorName }}, {{ when(old.createdAt) }}</span>
      </li>
    </ul>
    <p v-if="error" class="fr-error-text fr-mt-1v" role="alert">{{ error }}</p>
    <p class="fr-sr-only" role="status">{{ announce }}</p>
  </div>
</template>

<style scoped>
.verdict {
  margin-top: 0.5rem;
  padding-top: 0.5rem;
  border-top: 1px dashed var(--border-default-grey);
  font-size: 0.875rem;
}

.verdict__row {
  display: flex;
  flex-wrap: wrap;
  align-items: center;
  justify-content: space-between;
  gap: 0.5rem;
}

.verdict__state {
  display: inline-flex;
  flex-wrap: wrap;
  align-items: center;
  gap: 0.375rem;
}

.verdict__meta {
  color: var(--text-mention-grey);
  font-size: 0.8125rem;
}

.verdict__actions {
  display: flex;
  flex-wrap: wrap;
  align-items: center;
  gap: 0.25rem;
}

.verdict__form {
  display: flex;
  flex-direction: column;
  gap: 0.5rem;
  margin-top: 0.5rem;
}

.verdict__reasons {
  display: grid;
  grid-template-columns: repeat(auto-fill, minmax(13rem, 1fr));
  gap: 0.25rem 1rem;
  margin: 0;
}

.verdict__reasons legend {
  grid-column: 1 / -1;
}

.verdict__history {
  margin: 0.5rem 0 0;
  padding-left: 1rem;
}
</style>
