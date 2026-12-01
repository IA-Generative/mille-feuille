import { describe, expect, it, vi } from "vitest";
import { ref } from "vue";

import type { ObjectTable } from "@/composables/groupObjects";
import type { ObjectChange } from "@/composables/useDossierExtractions";
import { useObjectCorrections } from "@/composables/useObjectCorrections";

const value = (text: string, id: string, page = 1) => ({ value: text, page, outOfScope: false, elements: [{ id, versionId: `${id}-v1` }] });

function setup() {
  const source = ref<ObjectTable>({
    name: "Infraction",
    single: false,
    fields: ["date", "lieu"],
    highest: 4,
    rows: [
      { number: 1, cells: [[value("02/02", "a")], []] },
      { number: 2, cells: [[value("14/03", "b")], [value("Villefictive", "c")]] },
    ],
  });
  const save = vi.fn(async (changes: ObjectChange[]) =>
    changes.map((change) => ({ id: change.elementId ?? "nouveau", versionId: `${change.elementId ?? "nouveau"}-v2` })),
  );
  return { save, corrections: useObjectCorrections(source, () => save) };
}

describe("useObjectCorrections", () => {
  it("envoie le déplacement, puis le geste inverse sur la nouvelle version", async () => {
    const { save, corrections } = setup();

    await corrections.moveValue(2, "lieu", 0, 1);
    await corrections.undo();

    expect(save.mock.calls[0][0]).toEqual([{ elementId: "c", versionId: "c-v1", object: 1 }]);
    expect(save.mock.calls[1][0]).toEqual([{ elementId: "c", versionId: "c-v2", object: 2, value: "Villefictive" }]);
    expect(corrections.actions.value).toEqual([]);
  });

  it("envoie la fusion et la suppression en un bloc, et un nouvel objet évite les numéros retirés", async () => {
    const { save, corrections } = setup();

    await corrections.mergeObjects(2, 1);
    await corrections.removeObject(2);
    await corrections.moveValue(1, "date", 0, null);

    expect(save.mock.calls[0][0].map((c) => [c.elementId, c.object])).toEqual([["b", 1], ["c", 1]]);
    expect(save.mock.calls[1][0].map((c) => [c.elementId, c.rejected])).toEqual([["b", true], ["c", true]]);
    expect(save.mock.calls[2][0][0].object).toBe(5);
  });

  it("ajoute une valeur dans un objet vide, et la retire à l'annulation", async () => {
    const { save, corrections } = setup();

    expect(corrections.addObject()).toBe(5);
    expect(save).not.toHaveBeenCalled();
    expect(corrections.table.value.rows.map((row) => row.number)).toEqual([1, 2, 5]);

    await corrections.setValue(5, "lieu", 0, " Bourg ");
    await corrections.undo();

    expect(save.mock.calls[0][0]).toEqual([{ field: "lieu", value: "Bourg", object: 5 }]);
    expect(save.mock.calls[1][0]).toEqual([{ elementId: "nouveau", versionId: "nouveau-v2", object: 5, rejected: true }]);
  });

  it("ne note rien quand l'enregistrement échoue, et dit pourquoi", async () => {
    const { save, corrections } = setup();
    save.mockRejectedValueOnce(new Error("Ces valeurs ont été modifiées entre-temps."));

    await corrections.setValue(1, "date", 0, "03/02");

    expect(corrections.actions.value).toEqual([]);
    expect(corrections.error.value).toBe("Ces valeurs ont été modifiées entre-temps.");
  });
});
