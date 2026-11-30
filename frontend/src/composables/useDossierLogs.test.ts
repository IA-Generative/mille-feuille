import { describe, expect, it } from "vitest";

import { asText, durationLabel, filterLines, type TaskLog } from "./useDossierLogs";

const task: TaskLog = {
  id: "s1",
  label: "Classification documentaire",
  status: "échec",
  startedAt: "2026-11-30T10:00:00Z",
  endedAt: "2026-11-30T10:01:05Z",
  lines: [
    { id: "1", level: "info", message: "démarrée", createdAt: "t1" },
    { id: "2", level: "warning", message: "page 2 sans texte", createdAt: "t2" },
    { id: "3", level: "error", message: "modèle injoignable", createdAt: "t3" },
  ],
};

describe("journal des tâches", () => {
  it("filtre par gravité", () => {
    expect(filterLines(task.lines, "all")).toHaveLength(3);
    expect(filterLines(task.lines, "warnings").map((l) => l.id)).toEqual(["2", "3"]);
    expect(filterLines(task.lines, "errors").map((l) => l.id)).toEqual(["3"]);
  });

  it("donne la durée d'une tâche", () => {
    expect(durationLabel(task)).toBe("1 min 5 s");
    expect(durationLabel({ startedAt: task.startedAt }, Date.parse(task.startedAt!) + 4000)).toBe("4 s");
  });

  it("se copie en texte avec le filtre choisi", () => {
    expect(asText([task], "errors")).toBe("== Classification documentaire (échec, 1 min 5 s)\nt3 ERROR modèle injoignable");
  });
});
