import { render, screen, within } from "@testing-library/vue";
import VueDsfr from "@gouvminint/vue-dsfr";
import { describe, expect, it, vi } from "vitest";

import AdminWorkersTab from "@/components/admin/AdminWorkersTab.vue";
import CapabilityNotice from "@/components/CapabilityNotice.vue";
import { REFRESH_MS } from "@/composables/useWorkers";
import { mockApi } from "@/test/mockApi";

const global = { plugins: [VueDsfr], stubs: { VIcon: true } };
const renderTab = (active = true) => render(AdminWorkersTab, { props: { active }, global });
/** L'en-tête de la carte : les instances repliées ont aussi leur état. */
const header = (title: string) => within(screen.getByRole("heading", { name: title }).closest("header")!);
const card = (title: string) => within(screen.getByRole("heading", { name: title }).closest("article")!);

const instance = (pod: string, version: string) => ({
  instance_id: `celery@${pod}`,
  worker: "document_process",
  version,
  description: "",
  capabilities: ["text_extraction"],
  queues: ["document_process"],
  models: [],
  concurrency: 2,
  active_tasks: 1,
  started_at: "2026-11-27T08:00:00Z",
  last_beat_at: new Date().toISOString(),
  state: "available",
});

const WORKERS = [
  { capability: "text_extraction", state: "available", instances: [instance("a", "1.0.0"), instance("b", "0.9.0")] },
  { capability: "classification", state: "busy", instances: [] },
  { capability: "entity_extraction", state: "degraded", instances: [] },
  { capability: "ocr_table", state: "absent", instances: [] },
  { capability: "ocr_text", state: "unknown", instances: [] },
];

describe("AdminWorkersTab", () => {
  it("dit chaque état en toutes lettres et détaille les instances", async () => {
    mockApi.get("/api/admin/workers", WORKERS);
    renderTab();
    await screen.findByRole("heading", { name: "Extraction du texte" });

    expect(header("Extraction du texte").getByText("Disponible")).toBeTruthy();
    expect(header("Classification des pages").getByText("Occupé")).toBeTruthy();
    expect(header("Extraction des entités").getByText("Dégradé")).toBeTruthy();
    expect(header("Lecture des tableaux").getByText("Absent")).toBeTruthy();
    expect(header("Lecture du texte des scans").getByText("Inconnu")).toBeTruthy();
    expect(card("Extraction du texte").getByText(/Versions différentes entre instances/)).toBeTruthy();
    expect(card("Extraction du texte").getAllByText("1/2")).toHaveLength(2);
  });

  it("relit toutes les 20 s tant qu'elle est affichée, et s'arrête ensuite", async () => {
    vi.useFakeTimers();
    mockApi.get("/api/admin/workers", WORKERS);
    const view = renderTab();
    await vi.advanceTimersByTimeAsync(REFRESH_MS);
    expect(mockApi.calls).toHaveLength(2);

    await view.rerender({ active: false });
    await vi.advanceTimersByTimeAsync(REFRESH_MS * 3);
    expect(mockApi.calls).toHaveLength(2);
  });

  it("ne lit rien tant que l'onglet n'est pas ouvert", () => {
    renderTab(false);

    expect(mockApi.calls).toHaveLength(0);
  });
});

describe("CapabilityNotice", () => {
  const renderNotice = () => render(CapabilityNotice, { props: { capabilities: ["document_render"] }, global });

  it("prévient pour les capacités concernées, sans parler des autres", async () => {
    mockApi.get("/api/workers/capabilities", [
      { capability: "document_render", state: "degraded" },
      { capability: "ocr_text", state: "absent" },
    ]);
    renderNotice();

    expect(await screen.findByText(/En difficulté : génération des documents/)).toBeTruthy();
    expect(screen.queryByText(/lecture du texte/)).toBeNull();
  });

  it("ne dit rien quand tout va bien", async () => {
    mockApi.get("/api/workers/capabilities", []);
    renderNotice();
    await new Promise((resolve) => setTimeout(resolve));

    expect(screen.queryByRole("status")).toBeNull();
  });
});
