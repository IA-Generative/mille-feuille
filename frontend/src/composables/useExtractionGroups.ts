import { computed, reactive, type Ref } from "vue";

import type { EntityDefinition, EntityType } from "@/types/analyse";
import type { ExtractionGroup, FieldChange, GroupField } from "@/types/extractionGroup";

/**
 * Groupes d'extraction d'une analyse.
 *
 * Données simulées (#778) : les groupes restent en mémoire, ne sont ni enregistrés ni utilisés à l'extraction (#779).
 */
const store = reactive<Record<string, ExtractionGroup[]>>({});
let sequence = 0;
const nextId = (prefix: string) => `${prefix}-${++sequence}`;

export function resetExtractionGroups() {
  for (const key of Object.keys(store)) delete store[key];
}

const same = (a: string, b: string) => a.trim().toLocaleLowerCase("fr") === b.trim().toLocaleLowerCase("fr");

export function useExtractionGroups(analyseId: Ref<string>, entities: Ref<EntityDefinition[]>) {
  const groups = computed(() => store[analyseId.value] ?? []);

  const find = (groupId: string) => groups.value.find((group) => group.id === groupId);
  const exists = (entityId: string) => entities.value.some((entity) => entity.id === entityId);

  /** Les champs d'un groupe ; une entité qui n'existe plus (version restaurée) n'y figure pas. */
  function fieldsOf(group: ExtractionGroup): GroupField[] {
    return group.fields.filter((field) => field.entityId === null || exists(field.entityId));
  }

  /** Les entités rangées dans un groupe : elles ne sont plus dans la liste. */
  const groupedIds = computed(() => groups.value.flatMap((group) => group.fields.flatMap((f) => (f.entityId ? [f.entityId] : []))));

  // Une entité n'appartient qu'à un groupe.
  const available = computed(() => entities.value.filter((entity) => entity.name && !groupedIds.value.includes(entity.id)));

  /** Un nom est unique dans toute l'analyse : entités hors groupe et champs de tous les groupes. */
  function nameTaken(name: string, exceptFieldId?: string): boolean {
    const others = [
      ...entities.value.filter((entity) => !groupedIds.value.includes(entity.id)),
      ...groups.value.flatMap((group) => fieldsOf(group)).filter((field) => field.id !== exceptFieldId),
    ];
    return others.some((item) => same(item.name, name));
  }

  function addGroup(): string {
    const group: ExtractionGroup = {
      id: nextId("group"),
      name: "",
      instructions: "",
      cardinality: "unique",
      fields: [],
      labelIds: [],
      zones: [],
    };
    (store[analyseId.value] ??= []).push(group);
    return group.id;
  }

  /** Retire le groupe ; ses entités restent dans la liste, sans groupe. */
  function removeGroup(groupId: string) {
    store[analyseId.value] = groups.value.filter((group) => group.id !== groupId);
  }

  /**
   * Range une entité dans un groupe. Un groupe est extrait par l'IA : une entité simple devient sémantique.
   * Renvoie vrai dans ce cas, pour le dire.
   */
  function addEntity(groupId: string, entityId: string): boolean {
    const entity = available.value.find((item) => item.id === entityId);
    const group = find(groupId);
    if (!entity || !group) return false;
    const { name, type, definition } = entity;
    group.fields.push({ id: nextId("field"), entityId, name, type, definition, identifies: false, multiple: false });
    return entity.nature !== "sémantique";
  }

  /** Renvoie l'identifiant du champ créé, ou un message si le nom est refusé. */
  function createField(groupId: string, name: string, type: EntityType): { id: string } | { error: string } {
    const wanted = name.trim();
    if (!wanted) return { error: "Donnez un nom au champ." };
    if (nameTaken(wanted)) return { error: `« ${wanted} » existe déjà dans l'analyse.` };
    const id = nextId("field");
    find(groupId)?.fields.push({ id, entityId: null, name: wanted, type, definition: "", identifies: false, multiple: false });
    return { id };
  }

  function removeField(groupId: string, fieldId: string) {
    const group = find(groupId);
    if (group) group.fields = group.fields.filter((field) => field.id !== fieldId);
  }

  function setField(groupId: string, fieldId: string, change: FieldChange) {
    const field = find(groupId)?.fields.find((item) => item.id === fieldId);
    if (field) Object.assign(field, change);
  }

  function fieldNameError(field: GroupField): string {
    if (!field.name.trim()) return "Donnez un nom au champ.";
    return nameTaken(field.name, field.id) ? "Ce nom est déjà pris dans l'analyse." : "";
  }

  function nameError(group: ExtractionGroup): string {
    if (!group.name.trim()) return "";
    const twin = groups.value.some((other) => other.id !== group.id && same(other.name, group.name));
    return twin ? "Un autre groupe porte déjà ce nom." : "";
  }

  return {
    groups,
    groupedIds,
    available,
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
