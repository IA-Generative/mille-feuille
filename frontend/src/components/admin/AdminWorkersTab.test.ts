import { fireEvent, render, screen, within } from "@testing-library/vue";
import VueDsfr from "@gouvminint/vue-dsfr";
import { describe, expect, it } from "vitest";

import AdminWorkersTab from "@/components/admin/AdminWorkersTab.vue";
import { capabilityState } from "@/composables/useWorkers";
import type { WorkerInstance } from "@/types/workers";

const renderTab = () => render(AdminWorkersTab, { global: { plugins: [VueDsfr], stubs: { VIcon: true } } });
const card = (title: string) => within(screen.getByRole("heading", { name: title }).closest("article")!);
/** L'en-tête de la carte : les instances repliées ont aussi leur état. */
const header = (title: string) => within(screen.getByRole("heading", { name: title }).closest("header")!);
const instances = (...states: WorkerInstance["state"][]) => states.map((state) => ({ state }) as WorkerInstance);

describe("capabilityState", () => {
  it("suit les règles de l'épique", () => {
    expect(capabilityState([])).toBe("absent");
    expect(capabilityState(instances("degraded", "available"))).toBe("available");
    expect(capabilityState(instances("degraded", "busy"))).toBe("busy");
    expect(capabilityState(instances("degraded", "degraded"))).toBe("degraded");
  });
});

describe("AdminWorkersTab", () => {
  it("dit chaque état en toutes lettres, et garde une capacité sans instance", () => {
    renderTab();

    expect(header("Extraction du texte").getByText("Disponible")).toBeTruthy();
    expect(header("Classification des pages").getByText("Occupé")).toBeTruthy();
    expect(header("Extraction des entités").getByText("Dégradé")).toBeTruthy();
    expect(header("Lecture des tableaux").getByText("Absent")).toBeTruthy();
    expect(card("Lecture des tableaux").getByText(/0 instance/)).toBeTruthy();
  });

  it("détaille les instances et signale des versions différentes", () => {
    renderTab();
    const text = card("Extraction du texte");

    expect(text.getByText(/Versions différentes entre instances/)).toBeTruthy();
    expect(text.getByText("millefeuille-worker-document-7d9f")).toBeTruthy();
    expect(text.getByText("1/2")).toBeTruthy();
    expect(card("Classification des pages").queryByText(/Versions différentes/)).toBeNull();
  });

  it("montre l'état inconnu quand rien n'est lisible", async () => {
    renderTab();
    await fireEvent.click(screen.getByLabelText("Maquette : simuler un état illisible"));

    expect(screen.getAllByText("Inconnu")).toHaveLength(9);
    expect(screen.queryByText("Voir les instances")).toBeNull();
  });
});
