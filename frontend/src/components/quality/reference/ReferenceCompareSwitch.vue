<script setup lang="ts">
// La version en cours seule, ou face à une version précédente.
defineProps<{ current: string; earlier: string[] }>();
const compared = defineModel<string>({ required: true });
</script>

<template>
  <fieldset class="cs">
    <legend class="fr-sr-only">Comparer la version {{ current }} de l'analyse avec</legend>
    <label v-for="option in ['', ...earlier]" :key="option" class="cs__option">
      <input v-model="compared" type="radio" name="reference-compare" :value="option" class="fr-sr-only" />
      {{ option ? `Face à ${option}` : `${current} seule` }}
    </label>
  </fieldset>
</template>

<style scoped>
.cs {
  display: inline-flex;
  flex-wrap: wrap;
  align-self: flex-start;
  gap: 0.25rem;
  margin: 0;
  padding: 0.25rem;
  border: 0;
  border-radius: 999px;
  background: var(--background-alt-grey);
}

.cs__option {
  padding: 0.375rem 1rem;
  border-radius: 999px;
  font-size: 0.875rem;
  cursor: pointer;
}

.cs__option:has(input:checked) {
  background: var(--background-default-grey);
  box-shadow: 0 1px 3px rgb(0 0 0 / 12%);
  font-weight: 700;
}

.cs__option:has(input:focus-visible) {
  outline: 2px solid var(--background-action-high-blue-france);
  outline-offset: 1px;
}
</style>
