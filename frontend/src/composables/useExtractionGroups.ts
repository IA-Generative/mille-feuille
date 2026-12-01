import { computed, type Ref } from "vue";

import type { EntityDefinition, EntityType } from "@/types/analyse";
import type { ExtractionGroup, FieldChange } from "@/types/extractionGroup";

/**
 * Groupes d'extraction en cours de modification. Un champ d'un groupe est une entité de l'analyse qui désigne le
 * groupe : les deux listes s'enregistrent ensemble.
 */
let sequence = 0;
const nextId = (prefix: string) => `${prefix}-new-${++sequence}`;

const same = (a: string, b: string) => a.trim().toLocaleLowerCase("fr") === b.trim().toLocaleLowerCase("fr");

export function useExtractionGroups(entities: Ref<EntityDefinition[]>, groups: Ref<ExtractionGroup[]>) {
  const find = (groupId: string) => groups.value.find((group) => group.id === groupId);
  const entity = (entityId: string) => entities.value.find((item) => item.id === entityId);

  const fieldsOf = (group: ExtractionGroup) => entities.value.filter((item) => item.groupId === group.id);

  /** Les entités rangées dans un groupe : elles ne sont plus dans la liste. */
  const groupedIds = computed(() =>
    entities.value.filter((item) => item.groupId && find(item.groupId)).map((item) => item.id),
  );

  // Une entité n'appartient qu'à un groupe.
  const available = computed(() => entities.value.filter((item) => item.name && !groupedIds.value.includes(item.id)));

  const nameTaken = (name: string, exceptId?: string) =>
    entities.value.some((item) => item.id !== exceptId && same(item.name, name));

  function addGroup(): string {
    const group: ExtractionGroup = {
      id: nextId("group"),
      name: "",
      instructions: "",
      cardinality: "unique",
      labelIds: [],
      zones: [],
    };
    groups.value.push(group);
    return group.id;
  }

  /** L'entité retourne dans la liste, et continue d'être cherchée là où le groupe l'était. */
  function release(item: EntityDefinition) {
    const group = item.groupId ? find(item.groupId) : undefined;
    if (group) {
      item.labelIds = [...group.labelIds];
      item.zones = group.zones.map((zone) => ({ ...zone }));
    }
    item.groupId = null;
    item.identifies = false;
    item.multiple = false;
  }

  function removeGroup(groupId: string) {
    const group = find(groupId);
    if (!group) return;
    fieldsOf(group).forEach(release);
    groups.value = groups.value.filter((item) => item.id !== groupId);
  }

  /**
   * Range une entité dans un groupe. Un groupe est extrait par l'IA : une entité simple devient sémantique.
   * Renvoie vrai dans ce cas, pour le dire.
   */
  function addEntity(groupId: string, entityId: string): boolean {
    const item = available.value.find((candidate) => candidate.id === entityId);
    if (!item || !find(groupId)) return false;
    const switched = item.nature !== "sémantique";
    Object.assign(item, { groupId, nature: "sémantique", identifies: false, multiple: false });
    return switched;
  }

  /** Renvoie l'identifiant du champ créé, ou un message si le nom est refusé. */
  function createField(groupId: string, name: string, type: EntityType): { id: string } | { error: string } {
    const wanted = name.trim();
    if (!wanted) return { error: "Donnez un nom au champ." };
    if (nameTaken(wanted)) return { error: `« ${wanted} » existe déjà dans l'analyse.` };
    const id = nextId("entity");
    entities.value.push({
      id,
      name: wanted,
      definition: "",
      type,
      nature: "sémantique",
      labelIds: [],
      zones: [],
      groupId,
      identifies: false,
      multiple: false,
    });
    return { id };
  }

  function removeField(entityId: string) {
    const item = entity(entityId);
    if (item) release(item);
  }

  function setField(entityId: string, change: FieldChange) {
    const item = entity(entityId);
    if (item) Object.assign(item, change);
  }

  function nameError(group: ExtractionGroup): string {
    if (!group.name.trim()) return "";
    const twin = groups.value.some((other) => other.id !== group.id && same(other.name, group.name));
    return twin ? "Un autre groupe porte déjà ce nom." : "";
  }

  function fieldNameError(field: EntityDefinition): string {
    if (!field.name.trim()) return "Donnez un nom au champ.";
    return nameTaken(field.name, field.id) ? "Ce nom est déjà pris dans l'analyse." : "";
  }

  /** Ce qui empêche d'enregistrer, dit en clair. */
  const problems = computed<string[]>(() => {
    const found: string[] = [];
    for (const group of groups.value) {
      if (!group.name.trim()) found.push("Donnez un nom à chaque groupe.");
      else if (nameError(group)) found.push(`Deux groupes s'appellent « ${group.name} ».`);
      if (fieldsOf(group).length === 0) found.push(`Le groupe « ${group.name || "sans nom"} » n'a aucun champ.`);
    }
    if (groups.value.length > 0 && entities.value.some((item) => !item.name.trim() || nameTaken(item.name, item.id))) {
      found.push("Avec des groupes, chaque entité et chaque champ a un nom, différent des autres.");
    }
    return [...new Set(found)];
  });

  return {
    groups,
    groupedIds,
    available,
    problems,
    fieldsOf,
    fieldNameError,
    addGroup,
    removeGroup,
    addEntity,
    createField,
    removeField,
    setField,
    nameError,
  };
}
