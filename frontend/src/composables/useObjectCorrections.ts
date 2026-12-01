import { computed, ref, type Ref } from "vue";

import type { ObjectTable, ObjectValue } from "@/composables/groupObjects";
import type { ObjectChange, SavedElement } from "@/composables/useDossierExtractions";

export type SaveObjects = (changes: ObjectChange[]) => Promise<SavedElement[]>;

/**
 * Corrections des objets d'un groupe : changer, retirer ou ajouter une valeur, la déplacer vers un autre objet,
 * supprimer ou fusionner des objets. Chaque geste est enregistré tout de suite, en bloc, et peut être annulé (ce qui
 * enregistre le geste inverse : l'historique garde les deux).
 */
export function useObjectCorrections(source: Ref<ObjectTable>, save: () => SaveObjects | undefined) {
  const history = ref<{ label: string; inverse: ObjectChange[] }[]>([]);
  // Objets ajoutés encore vides : ils n'existent qu'à l'écran tant qu'aucune valeur n'y est.
  const pending = ref<number[]>([]);
  const busy = ref(false);
  const error = ref("");
  // La dernière version connue de chaque élément touché : celle que le geste inverse doit remplacer.
  const versions = new Map<string, string>();

  const table = computed<ObjectTable>(() => {
    const numbers = new Set(source.value.rows.map((row) => row.number));
    const empty = pending.value
      .filter((number) => !numbers.has(number))
      .map((number) => ({ number, cells: source.value.fields.map(() => [] as ObjectValue[]) }));
    return { ...source.value, rows: [...source.value.rows, ...empty].sort((a, b) => a.number - b.number) };
  });
  const actions = computed(() => history.value.map((step) => step.label));

  const title = (number: number) => `${table.value.name} ${number}`;
  const cell = (number: number, field: string) =>
    table.value.rows.find((row) => row.number === number)?.cells[table.value.fields.indexOf(field)];
  const nextNumber = () => Math.max(source.value.highest ?? 0, ...pending.value, ...source.value.rows.map((r) => r.number)) + 1;

  /** Les changements d'une valeur (un par élément qui la porte), et ceux qui les défont. */
  function change(value: ObjectValue, number: number, next: { object?: number; value?: string; rejected?: boolean }) {
    return (value.elements ?? []).map((element) => ({
      forward: { elementId: element.id, versionId: element.versionId, object: next.object ?? number, value: next.value, rejected: next.rejected },
      backward: { elementId: element.id, object: number, value: value.value },
    }));
  }

  async function send(changes: ObjectChange[]): Promise<SavedElement[] | null> {
    const perform = save();
    if (!perform || changes.length === 0) return null;
    busy.value = true;
    error.value = "";
    try {
      const saved = await perform(changes);
      for (const element of saved) versions.set(element.id, element.versionId);
      return saved;
    } catch (e) {
      error.value = e instanceof Error ? e.message : "La correction n'a pas été enregistrée.";
      return null;
    } finally {
      busy.value = false;
    }
  }

  async function apply(label: string, changes: ReturnType<typeof change>) {
    if (await send(changes.map((c) => c.forward))) {
      history.value.push({ label, inverse: changes.map((c) => c.backward) });
    }
  }

  /** Remplace la valeur d'indice `index` ; sans valeur à cet indice, en ajoute une. Un texte vide la retire. */
  async function setValue(number: number, field: string, index: number, text: string, page?: number) {
    const wanted = text.trim();
    const current = cell(number, field)?.[index];
    if ((current?.value ?? "") === wanted) return;
    if (current) {
      const verb = wanted ? "Valeur modifiée" : "Valeur retirée";
      await apply(`${verb} : ${field}, ${title(number)}`, change(current, number, wanted ? { value: wanted } : { rejected: true }));
      return;
    }
    const saved = await send([{ field, value: wanted, object: number, ...(page ? { page } : {}) }]);
    if (saved) {
      history.value.push({
        label: `Valeur ajoutée : ${field}, ${title(number)}`,
        inverse: saved.map((element) => ({ elementId: element.id, object: number, rejected: true })),
      });
    }
  }

  /** Déplace une valeur vers un autre objet (`null` : un nouvel objet). Rien n'y est écrasé. */
  async function moveValue(number: number, field: string, index: number, to: number | null) {
    const value = cell(number, field)?.[index];
    const target = to ?? nextNumber();
    if (!value || target === number) return;
    await apply(`Valeur déplacée : ${field}, ${title(number)} vers ${title(target)}`, change(value, number, { object: target }));
  }

  function addObject() {
    const number = nextNumber();
    pending.value.push(number);
    return number;
  }

  const everyValue = (number: number) => table.value.rows.find((row) => row.number === number)?.cells.flat() ?? [];

  async function removeObject(number: number) {
    const changes = everyValue(number).flatMap((value) => change(value, number, { rejected: true }));
    pending.value = pending.value.filter((other) => other !== number);
    await apply(`${title(number)} supprimé`, changes);
  }

  /** Verse un objet dans un autre ; deux valeurs différentes d'un champ restent toutes les deux. */
  async function mergeObjects(number: number, into: number) {
    if (number === into) return;
    const changes = everyValue(number).flatMap((value) => change(value, number, { object: into }));
    await apply(`${title(number)} fusionné dans ${title(into)}`, changes);
  }

  async function undo() {
    const step = history.value.at(-1);
    if (!step) return;
    const inverse = step.inverse.map((item) => ({ ...item, versionId: versions.get(item.elementId!) }));
    if (await send(inverse)) history.value.pop();
  }

  return { table, actions, busy, error, setValue, moveValue, addObject, removeObject, mergeObjects, undo };
}
