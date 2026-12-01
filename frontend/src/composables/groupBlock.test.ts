import { describe, expect, it } from "vitest";

import { fieldKeys, groupBlock, placeholderKey } from "@/composables/groupBlock";

describe("bloc d'un groupe pour un modèle", () => {
  it("donne des noms utilisables dans le fichier, tous différents", () => {
    expect(placeholderKey("Date d'infraction")).toBe("date_d_infraction");
    expect(placeholderKey("48SI")).toBe("champ_48si");
    expect(placeholderKey("???")).toBe("champ");
    expect(placeholderKey("Items")).toBe("champ_items");
    expect(fieldKeys(["lieu", "Lieu !"])).toEqual(["lieu", "lieu_2"]);
  });

  it("écrit une ligne de tableau répétée pour un groupe répété, des champs seuls sinon", () => {
    const block = groupBlock({ name: "Infraction", single: false, fields: ["date", "lieu"] });

    expect(block.rows).toEqual([
      ["{%tr for objet in infraction %}", ""],
      ["{{ objet.date }}", "{{ objet.lieu }}"],
      ["{%tr endfor %}", ""],
    ]);
    expect(groupBlock({ name: "Requérant", single: true, fields: ["nom"] }).placeholders).toEqual(["{{ requerant.nom }}"]);
  });
});
