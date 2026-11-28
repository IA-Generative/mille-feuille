<script setup lang="ts">
/** Audit d'une réponse mal notée (super admins) : la question, la réponse, ce que l'assistant a consulté. */
import AppModal from "@/components/AppModal.vue";
import { CHAT_REASONS, type AuditedAnswer } from "@/types/quality";

defineProps<{ answer: AuditedAnswer | null }>();
const emit = defineEmits<{ close: [] }>();
</script>

<template>
  <AppModal :opened="!!answer" title="Audit d'une réponse" @close="emit('close')">
    <template v-if="answer">
      <p class="fr-text--xs">
        Cette lecture est enregistrée (qui, quelle conversation, quand). {{ answer.dossierName }} · {{ answer.model }}
      </p>
      <h3 class="fr-text--md fr-mb-1v">Question</h3>
      <p>{{ answer.question }}</p>
      <h3 class="fr-text--md fr-mb-1v">Réponse</h3>
      <p>{{ answer.answer }}</p>
      <h3 class="fr-text--md fr-mb-1v">Retour</h3>
      <p>{{ answer.reasons.map((r) => CHAT_REASONS[r]).join(", ") }}<template v-if="answer.comment"> — « {{ answer.comment }} »</template></p>
      <h3 class="fr-text--md fr-mb-1v">Sources citées</h3>
      <p v-if="!answer.sources.length">Aucune.</p>
      <ul v-else>
        <li v-for="source in answer.sources" :key="source">{{ source }}</li>
      </ul>
      <h3 class="fr-text--md fr-mb-1v">Étapes</h3>
      <ul>
        <li v-for="(step, index) in answer.steps" :key="index">{{ step.tool }}<template v-if="step.durationMs !== null"> ({{ step.durationMs }} ms)</template></li>
        <li v-if="!answer.steps.length">Aucune.</li>
      </ul>
    </template>
  </AppModal>
</template>
