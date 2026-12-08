import { render, screen } from "@testing-library/vue";
import { describe, expect, it } from "vitest";

import EditorIntro from "@/components/analyses/EditorIntro.vue";

describe("EditorIntro", () => {
  it("affiche le contenu du slot", () => {
    render(EditorIntro, { slots: { default: "Listez les types de pièces." } });
    expect(screen.getByText("Listez les types de pièces.")).toBeTruthy();
  });

  it("pose l'id sur le texte, pour un aria-describedby", () => {
    render(EditorIntro, { props: { id: "intro" }, slots: { default: "Texte" } });
    expect(screen.getByText("Texte").id).toBe("intro");
  });

  it("sans id ni slot : rend un encart vide, sans erreur", () => {
    const { container } = render(EditorIntro);
    expect(container.textContent!.trim()).toBe("");
    expect(container.querySelector(".fr-alert--info")).not.toBeNull();
  });
});