import { describe, expect, it } from "vitest";
import { nextTick, ref } from "vue";

import { freshImport } from "@/test/singletons";

const NAMES = ["École", "Mairie", ...Array.from({ length: 23 }, (_, i) => `Pièce ${i + 1}`)];

// Module neuf : la taille de page (usePageSize) est partagée par toute l'application.
async function setup(names: string[] = NAMES) {
  const { useListView } = await freshImport(() => import("@/composables/useListView"));
  const items = ref(names.map((name, i) => ({ id: String(i), name })));
  const view = useListView(items, (item) => item.name);
  return { items, ...view };
}

describe("useListView : recherche", () => {
  it.each(["mairie", "MAIRIE", "  Mairie  "])("ignore la casse et les espaces autour (%j)", async (needle) => {
    const { query, filtered } = await setup();
    query.value = needle;
    expect(filtered.value.map((i) => i.name)).toEqual(["Mairie"]);
  });

  it.each(["", "   "])("recherche vide (%j) : toute la liste", async (needle) => {
    const { query, filtered } = await setup();
    query.value = needle;
    expect(filtered.value).toHaveLength(25);
  });

  it("aucun résultat : liste et page vides", async () => {
    const { query, filtered, paged } = await setup();
    query.value = "zzz";
    expect(filtered.value).toEqual([]);
    expect(paged.value).toEqual([]);
  });

  it("trouve un terme accentué saisi avec son accent", async () => {
    const { query, filtered } = await setup();
    query.value = "école";
    expect(filtered.value.map((i) => i.name)).toEqual(["École"]);
  });

  // Défaut connu : les accents ne sont pas neutralisés, « ecole » ne trouve pas « École ».
  it.fails("ignore les accents", async () => {
    const { query, filtered } = await setup();
    query.value = "ecole";
    expect(filtered.value.map((i) => i.name)).toEqual(["École"]);
  });

  it.each([
    [10, false, 10],
    [11, true, 1],
  ])("avec %i éléments : champ de recherche %s", async (count, visible, found) => {
    const { query, hasSearch, filtered } = await setup(Array.from({ length: count }, (_, i) => `n${i}`));
    query.value = "n3";
    expect(hasSearch.value).toBe(visible);
    expect(filtered.value).toHaveLength(found);
  });
});

describe("useListView : pagination", () => {
  it("première et dernière page", async () => {
    const { pageIndex, paged } = await setup();
    expect(paged.value).toHaveLength(10);
    expect(paged.value[0].id).toBe("0");
    pageIndex.value = 2;
    expect(paged.value.map((i) => i.id)).toEqual(["20", "21", "22", "23", "24"]);
  });

  it("page hors limites : vide", async () => {
    const { pageIndex, paged } = await setup();
    pageIndex.value = 9;
    expect(paged.value).toEqual([]);
  });

  it("une nouvelle recherche revient à la première page", async () => {
    const { query, pageIndex } = await setup();
    pageIndex.value = 2;
    query.value = "pièce";
    await nextTick();
    expect(pageIndex.value).toBe(0);
  });

  it("recule quand des suppressions vident la page courante", async () => {
    const { items, pageIndex, paged } = await setup();
    pageIndex.value = 2;
    items.value = items.value.slice(0, 12);
    await nextTick();
    expect(pageIndex.value).toBe(1);
    expect(paged.value).toHaveLength(2);
  });

  it("reveal va à la page de l'élément", async () => {
    const { pageIndex, reveal } = await setup();
    reveal("22");
    await nextTick();
    expect(pageIndex.value).toBe(2);
  });

  // Défaut connu : si une recherche était en cours, le watcher de `query` s'exécute après `reveal`
  // et ramène à la première page.
  it.fails("reveal garde la page de l'élément même après une recherche", async () => {
    const { query, pageIndex, reveal } = await setup();
    query.value = "mairie";
    await nextTick();
    reveal("22");
    await nextTick();
    expect(query.value).toBe("");
    expect(pageIndex.value).toBe(2);
  });

  it("reveal d'un identifiant inconnu ne change pas de page", async () => {
    const { pageIndex, reveal } = await setup();
    pageIndex.value = 1;
    reveal("inconnu");
    await nextTick();
    expect(pageIndex.value).toBe(1);
  });
});