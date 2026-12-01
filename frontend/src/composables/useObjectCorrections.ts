import { computed, ref, type Ref } from "vue";

import type { ObjectTable, ObjectValue } from "@/composables/groupObjects";

/**
 * Corrections des objets d'un groupe : changer, retirer ou ajouter une valeur, la déplacer vers un autre objet, ajouter,
 * supprimer ou fusionner des objets. Chaque geste s'annule.
 *
 * Données simulées (#781) : les corrections restent à l'écran et ne sont pas enregistrées.
 */
export function useObjectCorrections(source: Ref<ObjectTable>) {
  const history = ref<{ label: string; rows: ObjectTable["rows"] }[]>([]);
  const corrected = ref<ObjectTable["rows"] | null>(null);

  const table = computed<ObjectTable>(() => ({ ...source.value, rows: corrected.value ?? source.value.rows }));
  const actions = computed(() => history.value.map((step) => step.label));

  const copy = (rows: ObjectTable["rows"]) =>
    rows.map((row) => ({ number: row.number, cells: row.cells.map((cell) => cell.map((value) => ({ ...value }))) }));

  const column = (field: string) => table.value.fields.indexOf(field);
  const title = (number: number) => `${table.value.name} ${number}`;

  /** Applique un geste sur une copie ; l'état d'avant est gardé pour l'annuler. */
  function apply(label: string, change: (rows: ObjectTable["rows"]) => void) {
    const before = table.value.rows;
    const next = copy(before);
    change(next);
    history.value.push({ label, rows: copy(before) });
    corrected.value = next;
  }

  const cell = (rows: ObjectTable["rows"], number: number, field: string): ObjectValue[] | undefined =>
    rows.find((row) => row.number === number)?.cells[column(field)];

  const nextNumber = (rows: ObjectTable["rows"]) => Math.max(0, ...rows.map((row) => row.number)) + 1;

  /** Remplace la valeur d'indice `index` ; sans valeur à cet indice, en ajoute une. Un texte vide la retire. */
  function setValue(number: number, field: string, index: number, text: string) {
    const wanted = text.trim();
    const current = cell(table.value.rows, number, field);
    if (!current || (current[index]?.value ?? "") === wanted) return;
    const verb = !wanted ? "Valeur retirée" : current[index] ? "Valeur modifiée" : "Valeur ajoutée";
    apply(`${verb} : ${field}, ${title(number)}`, (rows) => {
      const values = cell(rows, number, field)!;
      if (!wanted) values.splice(index, 1);
      // Une valeur écrite à la main n'a pas de page, et n'est plus à vérifier.
      else values[index] = { value: wanted, page: values[index]?.page ?? 0, outOfScope: false };
    });
  }

  /** Déplace une valeur vers un autre objet (`null` : un nouvel objet). Rien n'y est écrasé. */
  function moveValue(number: number, field: string, index: number, to: number | null) {
    const value = cell(table.value.rows, number, field)?.[index];
    if (!value || to === number) return;
    const target = to ?? nextNumber(table.value.rows);
    apply(`Valeur déplacée : ${field}, ${title(number)} vers ${title(target)}`, (rows) => {
      if (!rows.some((row) => row.number === target)) rows.push({ number: target, cells: table.value.fields.map(() => []) });
      cell(rows, number, field)!.splice(index, 1);
      const values = cell(rows, target, field)!;
      if (!values.some((other) => other.value === value.value)) values.push({ ...value });
    });
  }

  function addObject() {
    const number = nextNumber(table.value.rows);
    apply(`${title(number)} ajouté`, (rows) => rows.push({ number, cells: table.value.fields.map(() => []) }));
    return number;
  }

  function removeObject(number: number) {
    apply(`${title(number)} supprimé`, (rows) => rows.splice(rows.findIndex((row) => row.number === number), 1));
  }

  /** Verse un objet dans un autre ; deux valeurs différentes d'un champ restent toutes les deux. */
  function mergeObjects(number: number, into: number) {
    if (number === into) return;
    apply(`${title(number)} fusionné dans ${title(into)}`, (rows) => {
      const from = rows.find((row) => row.number === number);
      const target = rows.find((row) => row.number === into);
      if (!from || !target) return;
      from.cells.forEach((values, i) => {
        for (const value of values) {
          if (!target.cells[i].some((other) => other.value === value.value)) target.cells[i].push(value);
        }
      });
      rows.splice(rows.indexOf(from), 1);
    });
  }

  function undo() {
    const step = history.value.pop();
    if (step) corrected.value = history.value.length > 0 ? step.rows : null;
  }

  return { table, actions, setValue, moveValue, addObject, removeObject, mergeObjects, undo };
}
