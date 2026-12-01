<script setup lang="ts">
import { ref } from "vue";

import ExtractionGroupCard from "@/components/analyses/ExtractionGroupCard.vue";
import type { useExtractionGroups } from "@/composables/useExtractionGroups";
import type { LabelDefinition } from "@/types/analyse";
import type { ExtractionGroup, GroupField } from "@/types/extractionGroup";

const props = defineProps<{ model: ReturnType<typeof useExtractionGroups>; labels: LabelDefinition[]; readonly?: boolean }>();
const { groups, available, fieldsOf, fieldNameError, addGroup, removeGroup, addEntity, createField, removeField, setField, nameError } = props.model;

const editingId = ref<string | null>(null);
const status = ref("");
const notice = ref("");

function add() {
  editingId.value = addGroup();
  status.value = "Groupe ajouté.";
}

function remove(group: ExtractionGroup) {
  removeGroup(group.id);
  status.value = `Groupe « ${group.name || "sans nom"} » supprimé ; ses entités reviennent dans la liste.`;
}

function addTo(group: ExtractionGroup, entityId: string) {
  const name = available.value.find((entity) => entity.id === entityId)?.name;
  const switched = addEntity(group.id, entityId);
  status.value = switched ? `« ${name} » est ajoutée au groupe et passe en sémantique.` : `« ${name} » est ajoutée au groupe.`;
  notice.value = switched ? `« ${name} » passe en sémantique : un groupe est extrait par l'IA.` : "";
}

function drop(group: ExtractionGroup, field: GroupField) {
  removeField(group.id, field.id);
  status.value = `« ${field.name} » est sorti du groupe.`;
}

function create(group: ExtractionGroup, name: string, type: Parameters<typeof createField>[2]) {
  const result = createField(group.id, name, type);
  if ("id" in result) status.value = `Champ « ${name.trim()} » créé.`;
  return result;
}
</script>

<template>
  <section class="extraction-groups" aria-labelledby="extraction-groups-title">
    <h4 id="extraction-groups-title" class="fr-h6 fr-mb-0">Groupes d'extraction</h4>
    <p class="fr-text--sm fr-mb-0">
      Un groupe réunit les informations d'un même objet : celles du requérant, ou, pour chaque infraction, sa date, son lieu et
      ses points.
    </p>
    <p class="fr-info-text fr-mb-0">Aperçu : les groupes ne sont pas encore enregistrés ni utilisés à l'extraction.</p>
    <p class="fr-sr-only" role="status">{{ status }}</p>
    <p v-if="notice" class="fr-info-text fr-mb-0">{{ notice }}</p>

    <p v-if="groups.length === 0" class="fr-text--sm fr-mb-0">Aucun groupe.</p>
    <ul v-else class="extraction-groups__list">
      <li v-for="group in groups" :key="group.id">
        <ExtractionGroupCard
          :group="group"
          :fields="fieldsOf(group)"
          :available="available"
          :field-name-error="fieldNameError"
          :labels="labels"
          :name-error="nameError(group)"
          :editing="editingId === group.id"
          :readonly="readonly"
          :create="(name, type) => create(group, name, type)"
          @edit="editingId = group.id"
          @done="editingId = null"
          @remove="remove(group)"
          @add-entity="(id) => addTo(group, id)"
          @remove-field="(field) => drop(group, field)"
          @change-field="(id, change) => setField(group.id, id, change)"
        />
      </li>
    </ul>

    <div v-if="!readonly">
      <DsfrButton label="Nouveau groupe" tertiary icon="ri-add-line" size="sm" @click="add" />
    </div>
  </section>
</template>

<style scoped>
.extraction-groups {
  display: flex;
  flex-direction: column;
  gap: 0.75rem;
}

.extraction-groups__list {
  display: flex;
  flex-direction: column;
  gap: 0.5rem;
  list-style: none;
  margin: 0;
  padding: 0;
}
</style>
