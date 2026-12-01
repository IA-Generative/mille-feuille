<script setup lang="ts">
// Reprendre les objets d'un groupe d'extraction dans le document : ce qu'il faut écrire, et ce qui sera relu.
import { computed, onMounted, ref, useId } from "vue";

import { groupBlock, type TemplateGroup } from "@/composables/groupBlock";
import { apiFetch } from "@/utils/api";

const props = defineProps<{ analyseId: string }>();

const selectId = useId();
const groups = ref<TemplateGroup[]>([]);
const selected = ref("");
const copied = ref("");

onMounted(async () => {
  try {
    const analyse = await apiFetch<any>(`/api/analyses/${props.analyseId}`);
    groups.value = (analyse.extraction.groups ?? []).map((group: any) => ({
      name: group.name,
      single: group.cardinality === "unique",
      fields: analyse.extraction.entities.filter((e: any) => e.group === group.name).map((e: any) => e.name),
    }));
  } catch {
    // Un complément : sans les groupes, l'éditeur fonctionne comme avant.
  }
});

const group = computed(() => groups.value.find((item) => item.name === selected.value) ?? groups.value[0]);
const block = computed(() => (group.value ? groupBlock(group.value) : null));

async function copy(text: string) {
  try {
    await navigator.clipboard.writeText(text);
    copied.value = `Copié : ${text}`;
  } catch {
    copied.value = "La copie n'a pas pu se faire : sélectionnez le texte.";
  }
}
</script>

<template>
  <details v-if="group && block" class="group-block">
    <summary>Reprendre les objets d'un groupe</summary>
    <div class="group-block__body">
      <p class="fr-text--sm fr-mb-0">
        Déclarez ensuite un champ nommé <code>{{ block.name }}</code>, dont la valeur vient de l'analyse, type d'élément
        « Groupe d'extraction ».
      </p>
      <div v-if="groups.length > 1">
        <label class="fr-label" :for="selectId">Groupe</label>
        <select :id="selectId" v-model="selected" class="fr-select">
          <option value="">{{ groups[0].name }}</option>
          <option v-for="item in groups.slice(1)" :key="item.name" :value="item.name">{{ item.name }}</option>
        </select>
      </div>

      <template v-if="group.single">
        <p class="fr-text--sm fr-mb-0">Dans LibreOffice, écrivez ces champs où vous voulez (cliquez pour copier) :</p>
        <ul class="group-block__codes">
          <li v-for="code in block.placeholders" :key="code">
            <button type="button" class="group-block__code" @click="copy(code)">{{ code }}</button>
          </li>
        </ul>
      </template>
      <template v-else>
        <p class="fr-text--sm fr-mb-0">
          Dans LibreOffice, faites un tableau de trois lignes sous vos titres et recopiez ceci. La première et la troisième
          disparaissent ; celle du milieu est répétée, une fois par objet « {{ group.name }} ».
        </p>
        <div class="group-block__scroll">
          <table class="group-block__table">
            <caption class="fr-sr-only">Texte à écrire dans le tableau du fichier</caption>
            <thead>
              <tr>
                <th v-for="field in group.fields" :key="field" scope="col">{{ field }}</th>
              </tr>
            </thead>
            <tbody>
              <tr v-for="(row, index) in block.rows" :key="index">
                <td v-for="(cell, column) in row" :key="column">
                  <button v-if="cell" type="button" class="group-block__code" @click="copy(cell)">{{ cell }}</button>
                </td>
              </tr>
            </tbody>
          </table>
        </div>
      </template>

      <p class="fr-text--sm fr-mb-0">
        L'instructeur relira les objets du dossier avant de générer le document. Un champ absent reste vide dans sa case.
      </p>
      <p class="fr-text--sm fr-mb-0" role="status">{{ copied }}</p>
    </div>
  </details>
</template>

<style scoped>
.group-block {
  border: 1px solid var(--border-default-grey);
  border-radius: 0.5rem;
}

.group-block summary {
  padding: 0.75rem 1rem;
  font-weight: 600;
  cursor: pointer;
}

.group-block__body {
  display: flex;
  flex-direction: column;
  gap: 0.75rem;
  padding: 0 1rem 1rem;
}

.group-block__codes {
  display: flex;
  flex-wrap: wrap;
  gap: 0.5rem;
  margin: 0;
  padding: 0;
  list-style: none;
  --ol-content: none;
}

.group-block__codes li::marker {
  content: none;
}

.group-block__scroll {
  overflow-x: auto;
}

.group-block__table {
  border-collapse: collapse;
  font-size: 0.8125rem;
}

.group-block__table th,
.group-block__table td {
  padding: 0.375rem 0.75rem;
  text-align: left;
  white-space: nowrap;
  border: 1px solid var(--border-default-grey);
}

.group-block__code {
  padding: 0.125rem 0.375rem;
  font-family: monospace;
  border-radius: 0.25rem;
  background: var(--background-alt-grey);
}
</style>
