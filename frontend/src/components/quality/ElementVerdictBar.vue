<script setup lang="ts">
/** Juger un résultat : juste, ou faux avec une raison. Discret tant qu'on ne s'en sert pas. */
import { computed, ref } from "vue";

import { useElementVerdicts } from "@/composables/useElementVerdicts";
import { VERDICT_REASONS, type VerdictReason } from "@/types/quality";

const props = defineProps<{ elementId: string; versionId: string; label: string; disabled?: boolean }>();

const { current, history, give, restore } = useElementVerdicts();
const verdict = computed(() => current(props.elementId));
const past = computed(() => history(props.elementId).slice(1));
const isTelling = ref(false);
const showHistory = ref(false);
const reason = ref<VerdictReason>("wrong_value");
const comment = ref("");
const announce = ref("");
const formId = computed(() => `verdict-${props.elementId}`);

function markCorrect() {
  give(props.elementId, props.versionId, "correct", null, "");
  isTelling.value = false;
  announce.value = `${props.label} : jugé juste.`;
}

function submitIncorrect() {
  give(props.elementId, props.versionId, "incorrect", reason.value, comment.value);
  isTelling.value = false;
  comment.value = "";
  announce.value = `${props.label} : jugé faux.`;
}

const summary = (v: NonNullable<typeof verdict.value>) =>
  v.verdict === "correct" ? "Juste" : `Faux · ${VERDICT_REASONS[v.reason ?? "other"]}`;
const when = (iso: string) => new Date(iso).toLocaleString("fr-FR", { dateStyle: "short", timeStyle: "short" });
</script>

<template>
  <div class="verdict">
    <div class="verdict__row">
      <span v-if="verdict" class="verdict__state">
        <VIcon :name="verdict.verdict === 'correct' ? 'ri-check-line' : 'ri-close-line'" scale="0.85" aria-hidden="true" />
        {{ summary(verdict) }}<template v-if="verdict.comment"> — « {{ verdict.comment }} »</template>
        <span class="verdict__meta">{{ verdict.authorName }}, {{ when(verdict.createdAt) }}</span>
      </span>
      <span v-else class="verdict__meta">Ce résultat est-il juste ?</span>
      <span class="verdict__actions">
        <button type="button" class="fr-btn fr-btn--sm fr-btn--tertiary-no-outline" :disabled="disabled" :aria-label="`Juste : ${label}`" @click="markCorrect">
          Juste
        </button>
        <button
          type="button"
          class="fr-btn fr-btn--sm fr-btn--tertiary-no-outline"
          :disabled="disabled"
          :aria-expanded="isTelling"
          :aria-controls="formId"
          :aria-label="`Faux : ${label}`"
          @click="isTelling = !isTelling"
        >
          Faux
        </button>
        <button v-if="past.length" type="button" class="fr-link fr-text--sm" :aria-expanded="showHistory" @click="showHistory = !showHistory">
          Historique ({{ past.length }})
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
      <p class="verdict__meta fr-mb-0">Pour corriger la valeur, utilisez « Modifier » : la valeur du modèle reste visible.</p>
      <div class="verdict__actions">
        <button type="submit" class="fr-btn fr-btn--sm">Enregistrer</button>
        <button type="button" class="fr-btn fr-btn--sm fr-btn--secondary" @click="isTelling = false">Annuler</button>
      </div>
    </form>

    <ul v-if="showHistory" class="verdict__history">
      <li v-for="old in past" :key="old.id">
        {{ summary(old) }} <span class="verdict__meta">{{ old.authorName }}, {{ when(old.createdAt) }}</span>
        <button type="button" class="fr-link fr-text--sm" @click="restore(elementId, old.id)">Restaurer</button>
      </li>
    </ul>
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
