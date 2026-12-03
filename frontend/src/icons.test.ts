import { describe, expect, it } from "vitest";

import collections from "./icons";

const RI_NAME = /\bri-[a-z0-9]+(?:-[a-z0-9]+)*/g;

// Code source lu par Vite (pas d'API Node : src/ est compilé avec les types « navigateur »).
// Exclus : les tests, les .d.ts et le fichier généré lui-même.
const sources = import.meta.glob(["/src/**/*.{vue,ts}", "!/src/**/*.test.ts", "!/src/**/*.d.ts", "!/src/icons.ts"], {
  query: "?raw",
  import: "default",
  eager: true,
}) as Record<string, string>;

/** Icônes `ri-*` citées dans le code, avec les fichiers qui les citent. */
function usedIcons(): Map<string, string[]> {
  const used = new Map<string, string[]>();
  for (const [file, code] of Object.entries(sources)) {
    for (const [name] of code.matchAll(RI_NAME)) {
      used.set(name, [...(used.get(name) ?? []), file]);
    }
  }
  return used;
}

const available = new Set(
  collections.flatMap(({ prefix, icons }) => Object.keys(icons).map((name) => `${prefix}-${name}`)),
);

describe("icônes hors-ligne", () => {
  it("embarque toutes les icônes ri-* utilisées dans le code", () => {
    // Garde : si le glob ne trouvait plus rien, le test passerait à vide.
    expect(usedIcons().size).toBeGreaterThan(0);
    const missing = [...usedIcons()]
      .filter(([name]) => !available.has(name))
      .map(([name, files]) => `${name} (${files.join(", ")})`);
    // Sinon : ajouter le nom (sans « ri- ») dans icons.source.ts, puis lancer `pnpm icons`.
    expect(missing).toEqual([]);
  });

  it("n'embarque pas d'icône inutilisée", () => {
    const used = usedIcons();
    // Sinon : retirer le nom de icons.source.ts, puis lancer `pnpm icons`.
    expect([...available].filter((name) => !used.has(name))).toEqual([]);
  });
});