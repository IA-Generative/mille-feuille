<script setup lang="ts">
/** Administration > Qualité du chat (#101) : les chiffres, puis l'audit des réponses mal notées (super admins). */
import { computed, ref } from "vue";

import AuditAnswerModal from "@/components/quality/AuditAnswerModal.vue";
import QualityStat from "@/components/quality/QualityStat.vue";
import { useChatMetrics } from "@/composables/useQualityMetrics";
import { CHAT_REASONS, type AuditedAnswer, type ChatReason } from "@/types/quality";
import { userMessage } from "@/utils/api";

const { metrics, audit, error, load, open } = useChatMetrics();
const opened = ref<AuditedAnswer | null>(null);
const openError = ref("");

async function openAnswer(messageId: string) {
  openError.value = "";
  try {
    opened.value = await open(messageId);
  } catch (failure) {
    openError.value = userMessage(failure, "Cette réponse n'a pas pu être ouverte.");
  }
}

defineExpose({ reload: () => load() });

const rated = computed(() => (metrics.value ? metrics.value.up + metrics.value.down : 0));
const percent = (part: number, total: number) => (total ? `${Math.round((part / total) * 100)} %` : "—");
const reasons = computed(() =>
  (Object.entries(metrics.value?.reasons ?? {}) as [ChatReason, number][]).sort((a, b) => b[1] - a[1]),
);
const decimal = (value: number | null, unit = "") => (value === null ? "—" : `${String(value).replace(".", ",")}${unit}`);
const tokens = (value: number) => new Intl.NumberFormat("fr-FR").format(value);
const when = (iso: string) => new Date(iso).toLocaleString("fr-FR", { dateStyle: "short", timeStyle: "short" });
</script>

<template>
  <section class="chat-quality">
    <h2 class="fr-h4 fr-mb-0">
      <VIcon name="ri-chat-check-line" class="fr-mr-1w" />
      Qualité du chat
    </h2>
    <p class="fr-text--xs fr-mb-0">Sur les 30 derniers jours.</p>
    <div v-if="error" class="fr-alert fr-alert--error fr-alert--sm" role="alert"><p>{{ error }}</p></div>
    <p v-else-if="!metrics" class="fr-text--sm" role="status">Lecture des chiffres…</p>
    <template v-if="metrics">
    <div class="chat-quality__stats">
      <QualityStat label="Réponses notées" :value="percent(rated, metrics.answers)" :hint="`${rated} sur ${metrics.answers}`" />
      <QualityStat label="Pouce vers le haut" :value="percent(metrics.up, rated)" />
      <QualityStat label="Pouce vers le bas" :value="percent(metrics.down, rated)" />
      <QualityStat label="Durée médiane" :value="decimal(metrics.medianSeconds, ' s')" :hint="`les plus lentes : ${decimal(metrics.slowSeconds, ' s')}`" />
    </div>

    <h3 class="fr-h6 fr-mb-0">Raisons des pouces vers le bas</h3>
    <ul class="chat-quality__reasons">
      <li v-for="[reason, count] in reasons" :key="reason">
        <span>{{ CHAT_REASONS[reason] }}</span>
        <span class="chat-quality__bar" :style="{ width: metrics.down ? `${(count / metrics.down) * 100}%` : '0' }" aria-hidden="true" />
        <span>{{ count }}</span>
      </li>
    </ul>

    <details>
      <summary class="fr-text--sm">Fiabilité et consommation</summary>
      <div class="chat-quality__stats fr-mt-1w">
        <QualityStat label="Réponses en erreur" :value="metrics.errorRate === null ? '—' : `${(metrics.errorRate * 100).toFixed(1).replace('.', ',')} %`" />
        <QualityStat label="Outils par réponse" :value="decimal(metrics.toolCallsPerAnswer)" />
        <QualityStat v-for="row in metrics.tokensByModel" :key="row.model" :label="`Jetons · ${row.model}`" :value="tokens(row.tokens)" />
      </div>
    </details>

    <h3 class="fr-h6 fr-mb-0">Audit des réponses mal notées</h3>
    <p class="fr-text--xs fr-mb-0">Réservé aux super admins. Chaque ouverture est enregistrée.</p>
    <p v-if="!audit.length" class="fr-text--sm">Aucune réponse mal notée.</p>
    <p v-if="openError" class="fr-error-text" role="alert">{{ openError }}</p>
    <ul class="chat-quality__audit">
      <li v-for="answer in audit" :key="answer.messageId">
        <button type="button" class="chat-quality__row" @click="openAnswer(answer.messageId)">
          <span>{{ answer.analyseName }} · {{ answer.reasons.map((r) => CHAT_REASONS[r]).join(", ") }}</span>
          <span class="chat-quality__hint">{{ when(answer.ratedAt) }}</span>
        </button>
      </li>
    </ul>
    <AuditAnswerModal :answer="opened" @close="opened = null" />
    </template>
  </section>
</template>

<style scoped>
.chat-quality {
  display: flex;
  flex-direction: column;
  gap: 1rem;
}

.chat-quality__stats {
  display: grid;
  grid-template-columns: repeat(auto-fill, minmax(12rem, 1fr));
  gap: 0.75rem;
}

.chat-quality__reasons {
  display: flex;
  flex-direction: column;
  gap: 0.375rem;
  max-width: 36rem;
  margin: 0;
  padding: 0;
  list-style: none;
  font-size: 0.875rem;
}

.chat-quality__reasons li {
  display: grid;
  grid-template-columns: 10rem 1fr 2.5rem;
  align-items: center;
  gap: 0.5rem;
}

.chat-quality__bar {
  height: 0.5rem;
  border-radius: 0.25rem;
  background: var(--background-action-high-blue-france);
}

.chat-quality__audit {
  display: flex;
  flex-direction: column;
  gap: 0.5rem;
  margin: 0;
  padding: 0;
  list-style: none;
}

.chat-quality__row {
  display: flex;
  justify-content: space-between;
  gap: 1rem;
  width: 100%;
  padding: 0.75rem 1rem;
  border: 1px solid var(--border-default-grey);
  border-radius: 0.75rem;
  font-size: 0.875rem;
  text-align: left;
}

.chat-quality__hint {
  color: var(--text-mention-grey);
  white-space: nowrap;
}
</style>
