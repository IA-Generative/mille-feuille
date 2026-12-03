import { afterEach, beforeEach, describe, expect, it, vi } from "vitest";

import { downloadCsv, toCsv } from "./csv";

const BOM = "\uFEFF";

describe("toCsv", () => {
  it("commence par le BOM, sépare par « ; » et termine les lignes par CRLF", () => {
    expect(toCsv(["Nom", "Ville"], [["Léa", "Paris"], ["Zoé", "Lyon"]])).toBe(`${BOM}Nom;Ville\r\nLéa;Paris\r\nZoé;Lyon`);
  });
  it("sans ligne : l'en-tête seul ; sans rien : le BOM seul", () => {
    expect(toCsv(["h"], [])).toBe(`${BOM}h`);
    expect(toCsv([], [])).toBe(BOM);
  });
  it.each([
    ["un point-virgule", "a;b", '"a;b"'],
    ["un guillemet (doublé)", 'x"y', '"x""y"'],
    ["un saut de ligne", "l1\nl2", '"l1\nl2"'],
    ["un retour chariot", "l1\rl2", '"l1\rl2"'],
  ])("une cellule avec %s est entourée de guillemets", (_nom, cell, expected) => {
    expect(toCsv(["h"], [[cell]])).toBe(`${BOM}h\r\n${expected}`);
  });
  it("une virgule n'est pas un séparateur : pas de guillemets", () => {
    expect(toCsv(["h"], [["a,b"]])).toBe(`${BOM}h\r\na,b`);
  });
  it("accents, emoji et HTML passent tels quels", () => {
    expect(toCsv(["h"], [["Élève 👍 <b>x</b>"]])).toBe(`${BOM}h\r\nÉlève 👍 <b>x</b>`);
  });
  it("très long : 5 000 lignes, un en-tête + 5 000 lignes", () => {
    const rows = Array.from({ length: 5000 }, (_, i) => [`ligne ${i}`]);
    expect(toCsv(["h"], rows).split("\r\n")).toHaveLength(5001);
  });

  // Défaut connu : une cellule qui commence par = + @ est interprétée comme une formule par Excel.
  // On ne teste pas « - » : « -2 » est un nombre légitime. Politique à décider (préfixer d'une apostrophe ?).
  it.fails("neutralise les cellules qui déclenchent une formule dans un tableur", () => {
    for (const cell of ["=1+1", "+1", "@SOMME(A1)"]) {
      expect(toCsv(["h"], [[cell]]).split("\r\n")[1]).not.toMatch(/^[=+@]/);
    }
  });
});

describe("downloadCsv", () => {
  // jsdom n'a ni createObjectURL ni revokeObjectURL.
  beforeEach(() => {
    URL.createObjectURL = vi.fn(() => "blob:test");
    URL.revokeObjectURL = vi.fn();
  });
  afterEach(() => {
    Reflect.deleteProperty(URL, "createObjectURL");
    Reflect.deleteProperty(URL, "revokeObjectURL");
  });

  it("déclenche le téléchargement sous le nom demandé, puis libère l'URL", () => {
    const click = vi.spyOn(HTMLAnchorElement.prototype, "click").mockImplementation(() => {});
    downloadCsv("suivi.csv", "a;b");
    const link = click.mock.contexts[0] as HTMLAnchorElement;
    expect(link.download).toBe("suivi.csv");
    expect(link.href).toBe("blob:test");
    const blob = vi.mocked(URL.createObjectURL).mock.calls[0][0] as Blob;
    expect(blob.type).toBe("text/csv;charset=utf-8");
    expect(URL.revokeObjectURL).toHaveBeenCalledWith("blob:test");
  });
});