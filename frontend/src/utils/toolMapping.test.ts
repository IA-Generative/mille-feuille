import { describe, expect, it } from "vitest";

import { toPreviewTool, toTool, toToolServer, type ToolOut, type ToolServerOut } from "./toolMapping";

const toolOut: ToolOut = {
  id: "t1", name: "search", description: "Cherche", kind: "mcp", server_id: "s1", side_effect: true, enabled: false, config: null,
};
const serverOut: ToolServerOut = {
  id: "s1", name: "Serveur", url: "https://mcp.test", auth_mode: "none" as ToolServerOut["auth_mode"], audience: null,
  visibility: "private" as ToolServerOut["visibility"], owner_name: "Léa", owned_by_me: true, synced_at: "2026-01-15T10:00:00Z", tools: [toolOut],
};

describe("toTool", () => {
  it("snake_case → camelCase", () => {
    expect(toTool(toolOut)).toEqual({ id: "t1", name: "search", description: "Cherche", kind: "mcp", serverId: "s1", sideEffect: true, enabled: false });
  });
  it("config nulle ou absente : la clé n'existe pas", () => {
    expect(toTool(toolOut)).not.toHaveProperty("config");
    const { config: _config, ...sansConfig } = toolOut;
    expect(toTool(sansConfig as ToolOut)).not.toHaveProperty("config");
  });
  it("config « collections » : conservée", () => {
    expect(toTool({ ...toolOut, config: "collections" })).toHaveProperty("config", "collections");
  });
  it("accents, emoji et HTML dans les textes : inchangés", () => {
    expect(toTool({ ...toolOut, name: "Légi 👍", description: "<b>x</b>" })).toMatchObject({ name: "Légi 👍", description: "<b>x</b>" });
  });
});

describe("toToolServer", () => {
  it("convertit le serveur et ses outils", () => {
    expect(toToolServer(serverOut)).toEqual({
      id: "s1", name: "Serveur", url: "https://mcp.test", authMode: "none", audience: null, visibility: "private",
      ownerName: "Léa", ownedByMe: true, syncedAt: "2026-01-15T10:00:00Z", tools: [toTool(toolOut)],
    });
  });
  it("aucun outil : tableau vide", () => expect(toToolServer({ ...serverOut, tools: [] }).tools).toEqual([]));
});

describe("toPreviewTool", () => {
  it("sans identifiant : le nom sert d'id, sans serveur, activé, de type mcp", () => {
    expect(toPreviewTool({ name: "n", description: "d", side_effect: false })).toEqual({
      id: "n", name: "n", description: "d", kind: "mcp", serverId: null, sideEffect: false, enabled: true,
    });
  });
});