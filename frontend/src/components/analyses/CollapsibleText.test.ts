import { render, screen } from "@testing-library/vue";
import { describe, expect, it, vi } from "vitest";
import { nextTick } from "vue";

import CollapsibleText from "@/components/analyses/CollapsibleText.vue";
import { button, click } from "@/test/listEditor";

/** jsdom ne calcule aucune mise en page : on fixe les hauteurs que lit le composant. */
function heights(content: number, visible = 40) {
  vi.spyOn(Element.prototype, "scrollHeight", "get").mockReturnValue(content);
  vi.spyOn(Element.prototype, "clientHeight", "get").mockReturnValue(visible);
}

async function setup(text = "Une définition") {
  const view = render(CollapsibleText, { props: { text } });
  await nextTick();
  return view;
}

const toggle = () => screen.queryByRole("button", { name: /Voir/ });

describe("CollapsibleText", () => {
  it("texte court : pas de bouton", async () => {
    heights(40);
    await setup();
    expect(screen.getByText("Une définition")).toBeTruthy();
    expect(toggle()).toBeNull();
  });

  it("texte vide : pas de bouton", async () => {
    heights(0, 0);
    await setup("");
    expect(toggle()).toBeNull();
  });

  it("texte long : déplie puis replie, aria-expanded à jour", async () => {
    heights(200);
    await setup();
    expect(button("Voir plus").getAttribute("aria-expanded")).toBe("false");
    await click("Voir plus");
    expect(button("Voir moins").getAttribute("aria-expanded")).toBe("true");
    await click("Voir moins");
    expect(button("Voir plus").getAttribute("aria-expanded")).toBe("false");
  });

  it("mesure de nouveau quand le texte change", async () => {
    heights(40);
    const { rerender } = await setup();
    heights(200);
    await rerender({ text: "Un texte bien plus long" });
    await vi.waitFor(() => expect(toggle()).not.toBeNull());
  });

  it("mesure de nouveau au redimensionnement et se désabonne au démontage", async () => {
    let resize!: () => void;
    const disconnect = vi.fn();
    vi.stubGlobal("ResizeObserver", class {
      constructor(callback: () => void) { resize = callback; }
      observe() {}
      disconnect = disconnect;
    });
    heights(40);
    const { unmount } = await setup();
    heights(200);
    resize();
    await nextTick();
    expect(toggle()).not.toBeNull();
    unmount();
    expect(disconnect).toHaveBeenCalled();
  });
});