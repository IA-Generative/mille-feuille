import { computed, ref } from "vue";

import { apiFetch, userMessage } from "@/utils/api";

// Le journal des tâches d'un dossier, réservé aux administrateurs (le serveur refuse les autres).

export type LogLevel = "debug" | "info" | "warning" | "error";

export interface LogLine {
  id: string;
  level: LogLevel;
  message: string;
  createdAt: string;
}

export interface TaskLog {
  id: string;
  label: string;
  status: "en_cours" | "terminé" | "échec";
  startedAt: string;
  endedAt?: string;
  output?: string;
  lines: LogLine[];
}

export type LogFilter = "all" | "warnings" | "errors";

const SHOWN: Record<LogFilter, LogLevel[]> = {
  all: ["debug", "info", "warning", "error"],
  warnings: ["warning", "error"],
  errors: ["error"],
};

export const filterLines = (lines: LogLine[], filter: LogFilter) => lines.filter((line) => SHOWN[filter].includes(line.level));

export function durationLabel(task: Pick<TaskLog, "startedAt" | "endedAt">, now = Date.now()): string {
  const end = task.endedAt ? Date.parse(task.endedAt) : now;
  const seconds = Math.max(0, Math.round((end - Date.parse(task.startedAt)) / 1000));
  return seconds < 60 ? `${seconds} s` : `${Math.floor(seconds / 60)} min ${seconds % 60} s`;
}

/** Le journal en texte, à coller dans un ticket. */
export function asText(tasks: TaskLog[], filter: LogFilter): string {
  return tasks
    .map((task) => {
      const lines = filterLines(task.lines, filter).map((l) => `${l.createdAt} ${l.level.toUpperCase()} ${l.message}`);
      return [`== ${task.label} (${task.status}, ${durationLabel(task)})`, ...lines].join("\n");
    })
    .join("\n\n");
}

export function useDossierLogs(dossierId: string) {
  const tasks = ref<TaskLog[]>([]);
  const isLoading = ref(true);
  const error = ref("");

  async function load() {
    try {
      const data = await apiFetch<any[]>(`/api/dossiers/${dossierId}/logs`);
      tasks.value = data.map((step) => ({
        id: step.id,
        label: step.label,
        status: step.status,
        startedAt: step.started_at,
        endedAt: step.ended_at ?? undefined,
        output: step.output ?? undefined,
        lines: step.logs.map((l: any) => ({ id: l.id, level: l.level, message: l.message, createdAt: l.created_at })),
      }));
      error.value = "";
    } catch (e) {
      error.value = userMessage(e, "Impossible de charger le journal.");
    } finally {
      isLoading.value = false;
    }
  }

  const running = computed(() => tasks.value.some((task) => task.status === "en_cours"));

  return { tasks, isLoading, error, running, load };
}
