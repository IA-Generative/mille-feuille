import { computed, reactive, type Ref } from "vue";

import type { EntityDefinition, EntityType } from "@/types/analyse";
import type { ExtractionGroup, GroupField } from "@/types/extractionGroup";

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
  const entityOf = (field: GroupField) => entities.value.find((entity) => entity.id === field.entityId);

  /** Les champs d'un groupe avec le nom et le type qui font foi ; une entité supprimée depuis n'y figure plus. */
  function fieldsOf(group: ExtractionGroup): GroupField[] {
    return group.fields.flatMap((field) => {
      if (field.entityId === null) return [field];
      const entity = entityOf(field);
      return entity ? [{ ...field, name: entity.name, type: entity.type }] : [];
    });
  }

  /** Nom du groupe de chaque entité rangée dans un groupe. */
  const groupNames = computed<Record<string, string>>(() =>
    Object.fromEntries(
      groups.value.flatMap((group) => group.fields.flatMap((f) => (f.entityId ? [[f.entityId, group.name || "(sans nom)"]] : []))),
    ),
  );

  // Une entité n'appartient qu'à un groupe, et l'extraction simple ne sait pas associer des valeurs entre elles.
  const available = computed(() =>
    entities.value.filter((entity) => entity.name && entity.nature === "sémantique" && !(entity.id in groupNames.value)),
  );
  const simpleCount = computed(() => entities.value.filter((entity) => entity.nature !== "sémantique").length);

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

  function addEntity(groupId: string, entityId: string) {
    const entity = available.value.find((item) => item.id === entityId);
    if (!entity) return;
    find(groupId)?.fields.push({
      id: nextId("field"),
      entityId,
      name: entity.name,
      type: entity.type,
      identifies: false,
      multiple: false,
    });
  }

  /** Les noms d'entités et de champs sont uniques dans toute l'analyse. Renvoie un message si le champ est refusé. */
  function createField(groupId: string, name: string, type: EntityType): string | null {
    const wanted = name.trim();
    if (!wanted) return "Donnez un nom au champ.";
    const taken = [...entities.value, ...groups.value.flatMap((group) => fieldsOf(group))].some((item) => same(item.name, wanted));
    if (taken) return `« ${wanted} » existe déjà dans l'analyse.`;
    find(groupId)?.fields.push({ id: nextId("field"), entityId: null, name: wanted, type, identifies: false, multiple: false });
    return null;
  }

  function removeField(groupId: string, fieldId: string) {
    const group = find(groupId);
    if (group) group.fields = group.fields.filter((field) => field.id !== fieldId);
  }

  function setField(groupId: string, fieldId: string, change: Partial<Pick<GroupField, "identifies" | "multiple">>) {
    const field = find(groupId)?.fields.find((item) => item.id === fieldId);
    if (field) Object.assign(field, change);
  }

  function nameError(group: ExtractionGroup): string {
    if (!group.name.trim()) return "";
    const twin = groups.value.some((other) => other.id !== group.id && same(other.name, group.name));
    return twin ? "Un autre groupe porte déjà ce nom." : "";
  }

  return {
    groups,
    groupNames,
    available,
    simpleCount,
    fieldsOf,
    addGroup,
    removeGroup,
    addEntity,
    createField,
    removeField,
    setField,
    nameError,
  };
}
