import { defineConfig, mergeConfig } from "vitest/config";

import viteConfig from "./vite.config";

// mergeConfig : on hérite du plugin Vue, de l'alias "@" et de __APP_VERSION__ de vite.config.ts.
// Pas de seconde déclaration à maintenir.
export default mergeConfig(
  viteConfig,
  defineConfig({
    test: {
      environment: "jsdom",
      setupFiles: ["./vitest.setup.ts"],
      globalSetup: ["./vitest.global-setup.ts"],
      include: ["src/**/*.test.ts"],
      exclude: ["e2e/**", "node_modules/**", "dist/**"], // e2e = Playwright
      restoreMocks: true,
      coverage: {
        provider: "v8",
        reporter: ["text", "lcov", "html"],
        include: ["src/**/*.{ts,vue}"], // sans ça, les fichiers jamais importés ne comptent pas
        exclude: ["src/test/**", "src/main.ts", "src/icons.ts", "src/**/*.d.ts", "src/**/*.test.ts"], // icons.ts : généré
        // Planchers : juste en dessous de la couverture mesurée, arrondie vers le bas (voir « Couverture » dans README.md).
        // Mesure de départ : instructions 0,21 %, branches 0,04 %, fonctions 0,24 %, lignes 0,24 %.
        // Mesure actuelle (global) : instructions 76,31 %, branches 68,14 %, fonctions 66,14 %, lignes 78,23 %.
        thresholds: {
          statements: 76,
          branches: 68,
          functions: 66,
          lines: 78,
          // Un seuil par dossier : une baisse dans utils/ ou composables/ ne peut plus se cacher derrière le global.
          // Mesure actuelle : utils/ 96,59 / 95,07 / 94,37 / 98,26 ; composables/ 82,97 / 76,20 / 80,27 / 84,55.
          "src/utils/**": { statements: 96, branches: 95, functions: 94, lines: 98 },
          "src/composables/**": { statements: 82, branches: 76, functions: 80, lines: 84 },
        },
      },
    },
  }),
);
