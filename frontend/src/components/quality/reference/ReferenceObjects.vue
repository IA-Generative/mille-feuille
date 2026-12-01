<script setup lang="ts">
// Mesure par objet : les objets sont-ils retrouvés, et les valeurs sont-elles dans le bon ?
import { computed, ref, useId } from "vue";
import { RouterLink } from "vue-router";

import PaginationBar from "@/components/PaginationBar.vue";
import { percent } from "@/components/quality/reference/scores";
import { explainGroup, fieldRates } from "@/composables/objectScores";
import { useReferenceObjectErrors } from "@/composables/useReferenceObjectErrors";
import type { ObjectError, ObjectErrorType } from "@/types/referenceObjects";
import type { GroupObjectScore } from "@/types/referenceObjects";

const props = defineProps<{ analyseId: string; measureId: string; groups: GroupObjectScore[] }>();

const types: ObjectErrorType[] = ["objet manqué", "objet en trop", "valeur mal placée", "valeur fausse", "valeur manquée"];
const groupId = useId();
const typeId = useId();
const selected = ref("");

const group = computed(() => props.groups.find((item) => item.name === selected.value) ?? props.groups[0]);
const errors = useReferenceObjectErrors(
  () => props.analyseId,
  () => props.measureId,
  () => group.value?.name ?? null,
);
const { items, total, hidden, type, pageIndex, pageSize } = errors;

const stats = computed(() => {
  const { expected, found, missed, extra } = group.value.objects;
  const misplaced = group.value.fields.reduce((sum, field) => sum + field.misplaced, 0);
  return [
    { label: "Objets retrouvés", value: `${found} / ${expected}`, hint: `${missed} manqué(s)` },
    { label: "Objets en trop", value: String(extra), hint: "Rendus sans être attendus" },
    { label: "Valeurs mal placées", value: String(misplaced), hint: "Bonnes, mais dans un autre objet" },
  ];
});

const viewer = (error: ObjectError) => ({
  name: "dossier-detail",
  params: { id: error.dossierId },
  query: { document: error.documentId, page: String(error.page) },
});
</script>

<template>
  <section class="ro" aria-labelledby="reference-objects-title">
    <h4 id="reference-objects-title" class="fr-h6 fr-mb-0">Objets des groupes</h4>

    <div v-if="groups.length > 1">
      <label class="fr-sr-only" :for="groupId">Groupe</label>
      <select :id="groupId" v-model="selected" class="rf-select">
        <option value="">{{ groups[0].name }}</option>
        <option v-for="item in groups.slice(1)" :key="item.name" :value="item.name">{{ item.name }}</option>
      </select>
    </div>

    <dl class="ro__stats rf-card">
      <div v-for="stat in stats" :key="stat.label" class="ro__stat">
        <dt class="rf-label">{{ stat.label }}</dt>
        <dd class="ro__value">{{ stat.value }}</dd>
        <dd class="rf-hint">{{ stat.hint }}</dd>
      </div>
    </dl>

    <p class="ro__explanation" aria-live="polite">{{ explainGroup(group).join(" ") }}</p>

    <div class="rf-card rf-scroll">
      <table class="rf-table">
        <caption class="fr-sr-only">Mesures par champ du groupe {{ group.name }}</caption>
        <thead>
          <tr>
            <th scope="col">Champ</th>
            <th scope="col">Précision</th>
            <th scope="col">Rappel</th>
            <th scope="col">Justes</th>
            <th scope="col">Mal placées</th>
            <th scope="col">En trop</th>
            <th scope="col">Manquées</th>
          </tr>
        </thead>
        <tbody>
          <tr v-for="field in group.fields" :key="field.name">
            <th scope="row">{{ field.name }}</th>
            <td>{{ percent(fieldRates(field).precision) }}</td>
            <td>{{ percent(fieldRates(field).recall) }}</td>
            <td>{{ field.right }}</td>
            <td>{{ field.misplaced }}</td>
            <td>{{ field.extra }}</td>
            <td>{{ field.missed }}</td>
          </tr>
        </tbody>
      </table>
    </div>

    <details class="rf-card">
      <summary>Erreurs ({{ group.errors }})</summary>
      <div class="ro__filter">
        <label class="fr-sr-only" :for="typeId">Type d'erreur</label>
        <select :id="typeId" v-model="type" class="rf-select">
          <option value="">Toutes les erreurs</option>
          <option v-for="item in types" :key="item" :value="item">{{ item }}</option>
        </select>
      </div>
      <p v-if="errors.error.value" class="fr-error-text" role="alert">{{ errors.error.value }}</p>
      <p v-if="hidden" class="rf-hint">{{ hidden }} erreur(s) dans des dossiers auxquels vous n'avez pas accès.</p>
      <p v-if="items.length === 0" class="rf-hint">Aucune erreur à montrer.</p>
      <ul v-else class="ro__errors">
        <li v-for="(error, index) in items" :key="index">
          <strong>{{ error.type }}</strong> · {{ group.name }} {{ error.object }}<template v-if="error.field"> · {{ error.field }}</template>
          <span class="rf-kind">
            Attendu : {{ error.expected ?? "rien" }} · Trouvé : {{ error.found ?? "rien" }} ·
            <RouterLink :to="viewer(error)">{{ error.documentName }}, page {{ error.page }}</RouterLink>
          </span>
        </li>
      </ul>
      <PaginationBar v-model:page-index="pageIndex" v-model:page-size="pageSize" :total="total" label="Erreurs par page" />
    </details>

    <details class="rf-card">
      <summary>Comment les objets sont comparés</summary>
      <ul class="fr-text--sm">
        <li>Un objet attendu et un objet trouvé sont rapprochés d'après leurs champs d'identification, puis par le plus de valeurs communes.</li>
        <li>Des champs d'identification différents interdisent le rapprochement.</li>
        <li>Une bonne valeur dans un autre objet est « mal placée » : elle compte contre la précision et le rappel.</li>
        <li>Les valeurs se comparent comme dans le reste de la mesure (casse, accents, formats de date et de nombre).</li>
      </ul>
    </details>
  </section>
</template>

<style scoped>
.ro {
  display: flex;
  flex-direction: column;
  gap: 0.75rem;
}

.ro__stats {
  display: grid;
  grid-template-columns: repeat(auto-fit, minmax(12rem, 1fr));
  margin: 0;
}

.ro__stat {
  padding: 1rem 1.5rem;
}

.ro__stat + .ro__stat {
  border-left: 1px solid var(--rf-line);
}

.ro__stat dd {
  margin: 0;
  padding: 0;
}

.ro__value {
  font-size: 1.75rem;
  font-weight: 700;
  line-height: 1.3;
}

.ro__explanation {
  margin: 0;
}

.ro__filter {
  margin-bottom: 0.75rem;
}

.ro__errors {
  list-style: none;
  margin-block: 0;
  padding: 0;
}

.ro__errors li {
  padding: 0.5rem 0;
  border-top: 1px solid var(--rf-line);
}
</style>
