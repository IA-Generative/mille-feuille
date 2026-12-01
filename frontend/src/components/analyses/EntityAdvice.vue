<script setup lang="ts">
const advice = [
  {
    title: "Quelle nature choisir",
    items: [
      "Sémantique (IA) : il faut comprendre le texte pour choisir la bonne valeur. Un rôle (nom du requérant, et pas celui de l'avocat), une date parmi plusieurs, une déduction, un oui ou non.",
      "Simple : la forme suffit à reconnaître la valeur (numéro d'article, code). En cas de doute, choisissez sémantique.",
    ],
  },
  {
    title: "Où chercher",
    items: [
      "Choisissez les labels des pièces où la valeur est attendue, et vérifiez que la classification les reconnaît.",
      "Entités qu'on peut confondre (nom, prénom, avocat) : donnez-leur les mêmes labels et placez-les à la suite.",
    ],
  },
  {
    title: "Pour de meilleurs résultats",
    items: [
      "Mettez les règles communes (rôle du requérant, format des dates, « ne devine rien ») dans le prompt d'extraction : l'extraction simple ne le lit pas.",
      "Mesurez avant et après avec le jeu de référence, en changeant une chose à la fois.",
    ],
  },
];
</script>

<template>
  <details class="entity-advice">
    <summary class="entity-advice__summary">Conseils pour bien extraire</summary>
    <div class="entity-advice__body">
      <section v-for="group in advice" :key="group.title">
        <h5 class="fr-text--sm fr-text--bold fr-mb-1v">{{ group.title }}</h5>
        <ul class="fr-text--sm fr-mb-0">
          <li v-for="item in group.items" :key="item">{{ item }}</li>
        </ul>
      </section>
    </div>
  </details>
</template>

<style scoped>
.entity-advice {
  border: 1px solid var(--border-default-grey);
  border-radius: 0.5rem;
  background: var(--background-alt-grey);
}

.entity-advice__summary {
  cursor: pointer;
  padding: 0.75rem 1rem;
  font-weight: 600;
}

.entity-advice__body {
  display: flex;
  flex-direction: column;
  gap: 1rem;
  padding: 0 1rem 1rem;
}
</style>
