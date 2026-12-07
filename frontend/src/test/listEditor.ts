// Helpers communs aux éditeurs de liste (LabelsEditor, EntitiesEditor).
import { fireEvent, screen } from "@testing-library/vue";
import { expect } from "vitest";
import { nextTick } from "vue";

import { mockApi } from "@/test/mockApi";

export const button = (name: string) => screen.getByRole("button", { name }) as HTMLButtonElement;
export const click = (name: string) => fireEvent.click(button(name));
export const textbox = (name: string | RegExp) => screen.getByRole("textbox", { name }) as HTMLInputElement;

/** Les noms accessibles de tous les boutons affichés, calculés comme le ferait un lecteur d'écran. */
export function buttonNames(): string[] {
  const names: string[] = [];
  screen.queryAllByRole("button", { name: (name) => (names.push(name), true) });
  return names;
}

export const duplicates = (names: string[]) => names.filter((name, index) => names.indexOf(name) !== index);

/** Les annonces en cours (l'éditeur d'entités a plusieurs zones role="status"). */
export const announcements = () =>
  screen.getAllByRole("status").map((zone) => zone.textContent!.trim()).filter(Boolean);

/** Clic natif, puis vérifie que la zone est d'abord vidée et ensuite remplie. */
export async function expectAnnounced(trigger: string, message: string) {
  button(trigger).click();
  await nextTick();
  expect(announcements()).not.toContain(message);
  await nextTick();
  expect(announcements()).toContain(message);
}

/**
 * Simule le LLM derrière apiFetch : la réponse n'arrive que lorsque le test le décide.
 * `answer` envoie le JSON proposé, `fail` fait échouer l'appel.
 */
export function mockLlm() {
  let resolve!: (value: { content: string }) => void;
  let reject!: (reason: unknown) => void;
  mockApi.post("/api/llm/complete", () => new Promise((ok, ko) => ((resolve = ok), (reject = ko))));
  return {
    async answer(json: unknown) {
      await nextTick();
      resolve({ content: JSON.stringify(json) });
    },
    async fail(reason: unknown) {
      await nextTick();
      reject(reason);
    },
  };
}

/** Les appels qui modifient des données : tout sauf les lectures. */
export const writes = () => mockApi.calls.filter((call) => call.method !== "GET");