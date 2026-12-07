import { fireEvent, render, screen } from "@testing-library/vue";
import { beforeEach, describe, expect, it, vi } from "vitest";
import { nextTick } from "vue";

import PromptEditor from "@/components/analyses/PromptEditor.vue";
import { ASSIST_MIN_WORDS_HINT } from "@/composables/useLlmAssist";
import { mockApi } from "@/test/mockApi";

const ASSIST = "Aide à la rédaction du prompt";
const PROMPT = "Classer chaque document reçu";

// Le sélecteur de modèle du bouton d'aide charge le catalogue au montage.
beforeEach(() => {
  mockApi.get("/api/models", { models: [] });
});

function setup(props: Record<string, unknown> = {}, slots: Record<string, string> = {}) {
  return render(PromptEditor, { props: { prompt: PROMPT, versions: [], ...props }, slots });
}

const button = (name: string) => screen.getByRole("button", { name }) as HTMLButtonElement;
const textbox = () => screen.getByRole("textbox", { name: /Prompt \(Markdown\)/ }) as HTMLTextAreaElement;
const status = () => screen.getByRole("status");

async function edit(value: string) {
  await fireEvent.click(button("Modifier"));
  await fireEvent.update(textbox(), value);
}

/** Les textes des éléments désignés par aria-describedby. Échoue si un identifiant ne pointe sur rien. */
function describedBy(element: HTMLElement): string {
  const ids = element.getAttribute("aria-describedby")?.split(/\s+/).filter(Boolean) ?? [];
  return ids
    .map((id) => {
      const target = document.getElementById(id);
      expect(target, `aria-describedby : aucun élément #${id}`).not.toBeNull();
      return target!.textContent!.trim();
    })
    .join(" ");
}

describe("PromptEditor : bouton d'aide", () => {
  const suggestPrompt = vi.fn();

  it.each(["", "un", "un deux", "   un    deux   "])("grisé sous 3 mots (%j), avec un message relié", async (prompt) => {
    setup({ prompt, suggestPrompt });
    expect(button(ASSIST).disabled).toBe(true);
    expect(screen.getByText(ASSIST_MIN_WORDS_HINT)).toBeTruthy();
    expect(describedBy(button(ASSIST))).toBe(ASSIST_MIN_WORDS_HINT);
  });

  it("actif à partir de 3 mots : plus de message ni de description", async () => {
    setup({ prompt: "un deux", suggestPrompt });
    await edit("un deux trois");
    expect(button(ASSIST).disabled).toBe(false);
    expect(button(ASSIST).hasAttribute("aria-describedby")).toBe(false);
    expect(screen.queryByText(ASSIST_MIN_WORDS_HINT)).toBeNull();
  });

  it("absent sans suggestPrompt", () => {
    setup({ prompt: "un" });
    expect(screen.queryByRole("button", { name: ASSIST })).toBeNull();
    expect(screen.queryByText(ASSIST_MIN_WORDS_HINT)).toBeNull();
  });

  it("annonce la génération puis le résultat, et affiche l'aperçu", async () => {
    let answer!: (text: string) => void;
    suggestPrompt.mockReturnValue(new Promise<string>((resolve) => (answer = resolve)));
    setup({ suggestPrompt });
    await edit("contrôler les pièces");

    await fireEvent.click(button(ASSIST));
    await nextTick();
    expect(status().textContent).toBe("Génération du prompt en cours…");
    expect(button("Génération...").disabled).toBe(true);
    expect(suggestPrompt).toHaveBeenCalledWith("contrôler les pièces", null);

    answer("Prompt proposé par la simulation");
    await vi.waitFor(() => expect(status().textContent).toBe("Prompt généré, aperçu affiché."));
    expect(screen.getByText("Prompt proposé par la simulation")).toBeTruthy();
    expect(button("Aperçu").getAttribute("aria-pressed")).toBe("true");
  });

  it.each([
    [new Error("Hub indisponible"), "Hub indisponible"],
    ["panne", "Échec de l'aide IA."],
  ])("échec (%s) : alerte, annonce vidée, brouillon conservé", async (error, message) => {
    const alert = vi.fn();
    vi.stubGlobal("alert", alert);
    let fail!: (reason: unknown) => void;
    suggestPrompt.mockReturnValue(new Promise<string>((_resolve, reject) => (fail = reject)));
    setup({ suggestPrompt });

    await fireEvent.click(button(ASSIST));
    await nextTick();
    expect(status().textContent).toBe("Génération du prompt en cours…");

    fail(error); // après l'annonce, comme une vraie réponse du réseau
    await vi.waitFor(() => expect(alert).toHaveBeenCalledWith(message));
    await nextTick();
    expect(status().textContent).toBe("");
    expect(screen.getByText(PROMPT)).toBeTruthy();
    expect(button(ASSIST).disabled).toBe(false);
  });
});

describe("PromptEditor : enregistrement", () => {
  it("« Enregistrer » n'est actif qu'après modification", async () => {
    setup();
    expect(button("Enregistrer").disabled).toBe(true);
    expect(screen.getByText("Aucune modification à enregistrer.")).toBeTruthy();

    await edit("Nouveau texte");
    expect(button("Enregistrer").disabled).toBe(false);
    expect(screen.queryByText("Aucune modification à enregistrer.")).toBeNull();

    await fireEvent.update(textbox(), PROMPT);
    expect(button("Enregistrer").disabled).toBe(true);
  });

  it("émet le texte, repasse en aperçu et place le focus sur le titre", async () => {
    const { emitted } = setup();
    await edit("Nouveau texte");
    await fireEvent.click(button("Enregistrer"));
    await nextTick();

    expect(emitted().save).toEqual([["Nouveau texte"]]);
    expect(button("Aperçu").getAttribute("aria-pressed")).toBe("true");
    expect(document.activeElement).toBe(screen.getByRole("heading", { name: "Prompt" }));
  });

  it("relit une annonce identique : la zone est vidée avant d'être remplie", async () => {
    const { rerender } = setup();

    for (const [index, text] of ["Premier texte", "Second texte"].entries()) {
      await edit(text);
      button("Enregistrer").click(); // clic natif : on observe chaque rafraîchissement
      await nextTick();
      expect(status().textContent, `vidée avant l'annonce ${index + 1}`).toBe("");
      await nextTick();
      expect(status().textContent).toBe("Prompt enregistré.");
      await rerender({ prompt: text }); // le parent renvoie le prompt enregistré
    }
  });

  it("un nouveau prompt reçu remplace le brouillon", async () => {
    const { rerender } = setup();
    await edit("Brouillon");
    await rerender({ prompt: "Version du serveur" });
    expect(textbox().value).toBe("Version du serveur");
    expect(button("Enregistrer").disabled).toBe(true);
  });

  it("relaie la restauration d'une version", async () => {
    const { emitted } = setup({ versions: [{ id: "v1", content: "Ancien", createdAt: "2026-01-01T00:00:00Z" }] });
    await fireEvent.click(button("Historique des versions (1)"));
    await fireEvent.click(button("Restaurer"));
    expect(emitted().restore).toEqual([["v1"]]);
  });
});

describe("PromptEditor : Aperçu / Modifier", () => {
  const pressed = () => [button("Aperçu").getAttribute("aria-pressed"), button("Modifier").getAttribute("aria-pressed")];

  it("aria-pressed est exclusif et suit les clics", async () => {
    setup();
    expect(pressed()).toEqual(["true", "false"]);
    await fireEvent.click(button("Modifier"));
    expect(pressed()).toEqual(["false", "true"]);
    await fireEvent.click(button("Aperçu"));
    expect(pressed()).toEqual(["true", "false"]);
  });

  it("sans prompt, s'ouvre en édition", () => {
    setup({ prompt: "  " });
    expect(pressed()).toEqual(["false", "true"]);
    expect(textbox()).toBeTruthy();
  });
});

describe("PromptEditor : slot description", () => {
  it("avec : le texte est affiché et décrit le champ", async () => {
    setup({}, { description: "Décrivez la tâche du modèle." });
    expect(screen.getByText("Décrivez la tâche du modèle.")).toBeTruthy();
    await fireEvent.click(button("Modifier"));
    expect(describedBy(textbox())).toContain("Décrivez la tâche du modèle.");
  });

  it("sans : se monte, sans description pendante", async () => {
    setup();
    await fireEvent.click(button("Modifier"));
    expect(describedBy(textbox())).toBe("");
  });
});

describe("PromptEditor : contenus limites", () => {
  it("texte vide : message d'aide, et effacer un prompt est enregistrable", async () => {
    const { emitted } = setup();
    await edit("");
    await fireEvent.click(button("Aperçu"));
    expect(screen.getByText(/Aucun prompt défini/)).toBeTruthy();
    await fireEvent.click(button("Enregistrer"));
    expect(emitted().save).toEqual([[""]]);
  });

  it.each([
    ["très long texte", "mot ".repeat(20_000)],
    ["caractères spéciaux", "É à ç œ « » ’ € 🚀 & < > \" ' ${x} {{ y }}\n\tfin"],
  ])("%s : conservé tel quel jusqu'à l'enregistrement", async (_cas, text) => {
    const { emitted } = setup();
    await edit(text);
    expect(textbox().value).toBe(text);
    await fireEvent.click(button("Enregistrer"));
    expect(emitted().save).toEqual([[text]]);
  });

  it("affiche les chevrons et esperluettes comme du texte", () => {
    setup({ prompt: "a < b & c > d" });
    expect(screen.getByText("a < b & c > d")).toBeTruthy();
  });

  // Défaut connu (sécurité) : le HTML du prompt est injecté tel quel dans l'aperçu (MarkdownText, v-html).
  it.fails("n'injecte pas le HTML saisi dans la page", () => {
    const { container } = setup({ prompt: 'Texte <img src="x" onerror="alert(1)">' });
    expect(container.querySelector("img[onerror]")).toBeNull();
  });
});