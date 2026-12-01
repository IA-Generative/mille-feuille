import { describe, expect, it } from "vitest";
import { ref } from "vue";

import type { ObjectTable } from "@/composables/groupObjects";
import { useObjectCorrections } from "@/composables/useObjectCorrections";

const value = (text: string, page = 1) => ({ value: text, page, outOfScope: false });

function setup() {
  const source = ref<ObjectTable>({
    name: "Infraction",
    single: false,
    fields: ["date", "lieu"],
    rows: [
      { number: 1, cells: [[value("02/02")], []] },
      { number: 2, cells: [[value("14/03")], [value("Villefictive", 2)]] },
    ],
  });
  const corrections = useObjectCorrections(source);
  const view = () => corrections.table.value.rows.map((row) => [row.number, ...row.cells.map((c) => c.map((v) => v.value))]);
  return { source, corrections, view };
}

describe("useObjectCorrections", () => {
  it("déplace une valeur vers l'objet voulu ou un nouveau, sans toucher à la source", () => {
    const { source, corrections, view } = setup();

    corrections.moveValue(2, "lieu", 0, 1);
    corrections.moveValue(2, "date", 0, null);

    expect(view()).toEqual([
      [1, ["02/02"], ["Villefictive"]],
      [2, [], []],
      [3, ["14/03"], []],
    ]);
    expect(source.value.rows[1].cells[1]).toHaveLength(1);
  });

  it("modifie, retire et ajoute des valeurs ; une saisie identique ne compte pas", () => {
    const { corrections, view } = setup();

    corrections.setValue(1, "date", 0, " 02/02 ");
    expect(corrections.actions.value).toEqual([]);
    corrections.setValue(1, "date", 0, "03/02");
    corrections.setValue(1, "lieu", 0, "Bourg");
    corrections.setValue(2, "lieu", 0, "");

    expect(view()).toEqual([
      [1, ["03/02"], ["Bourg"]],
      [2, ["14/03"], []],
    ]);
    expect(corrections.table.value.rows[0].cells[1][0].page).toBe(0);
  });

  it("fusionne sans rien perdre, supprime, ajoute, et annule geste par geste", () => {
    const { corrections, view } = setup();

    corrections.mergeObjects(2, 1);
    expect(view()).toEqual([[1, ["02/02", "14/03"], ["Villefictive"]]]);
    expect(corrections.addObject()).toBe(2);
    corrections.removeObject(1);
    expect(view()).toEqual([[2, [], []]]);

    corrections.undo();
    corrections.undo();
    corrections.undo();

    expect(view()).toEqual([
      [1, ["02/02"], []],
      [2, ["14/03"], ["Villefictive"]],
    ]);
    expect(corrections.actions.value).toEqual([]);
  });
});
