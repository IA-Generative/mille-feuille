<script setup lang="ts">
// Ce qui compte comme « juste » : affiché avec les chiffres, pour qu'on sache ce qu'ils disent.
</script>

<template>
  <details class="cr rf-card">
    <summary>Comment on compare</summary>
    <ul>
      <li>Seules les pages vérifiées en entier comptent. Les valeurs rejetées ne sont pas attendues.</li>
      <li>Texte : la casse, les accents et les espaces ne comptent pas.</li>
      <li>Dates et nombres : comparés par leur valeur (« 3 mai 2026 » et « 03/05/2026 » sont égaux).</li>
      <li>Valeurs multiples : chacune compte pour un cas, quel que soit l'ordre.</li>
      <li>Une valeur fausse compte deux fois : « en trop » (ce qui est trouvé) et « manquée » (ce qui était attendu).</li>
      <li>Une valeur juste trouvée sur une autre page est comptée « en trop » ici et « manquée » là.</li>
      <li>Les passages et les zones ne sont pas comparés : seulement la valeur et sa page.</li>
      <li>Entre deux versions, classes et entités sont rapprochées même renommées ; l'ensemble ne porte que sur celles mesurées des deux côtés.</li>
      <li>Une entité ajoutée après la relecture d'une page n'y est pas mesurée.</li>
      <li>Une page qu'un modèle n'a pas pu traiter ne compte pas.</li>
      <li>Les résultats déjà présents sur les dossiers ne sont pas mesurés : seule la relance l'est.</li>
    </ul>
  </details>
</template>

<style scoped>
.cr {
  font-size: 0.875rem;
}
</style>
