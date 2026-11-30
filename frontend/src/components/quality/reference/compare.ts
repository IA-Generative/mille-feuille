// Ce qui diffère entre deux versions de l'analyse mesurées sur les mêmes pages. On rapproche par identifiant.
import { scores, total } from "@/components/quality/reference/scores";
import type { DefinitionScore, ReferenceError } from "@/types/referenceSet";

export type Change = "added" | "removed" | "modified" | "same";

export interface ComparedRow {
  id: string;
  kind: DefinitionScore["kind"];
  name: string;
  /** Nom d'avant, s'il a changé. */
  formerName: string | null;
  change: Change;
  before: DefinitionScore | null;
  after: DefinitionScore | null;
  /** Écart de F1 en points ; null quand les deux côtés ne se comparent pas. */
  delta: number | null;
}

const f1 = (row: DefinitionScore | null) => (row?.covered ? scores(row).f1 : null);

export function compareRows(before: DefinitionScore[], after: DefinitionScore[]): ComparedRow[] {
  const ids = [...new Set([...after, ...before].map((s) => s.id))];
  const rows = ids.map((id): ComparedRow => {
    const old = before.find((s) => s.id === id) ?? null;
    const now = after.find((s) => s.id === id) ?? null;
    const change: Change = !old ? "added" : !now ? "removed" : old.revision !== now.revision ? "modified" : "same";
    const [a, b] = [f1(old), f1(now)];
    const one = (now ?? old)!;
    return {
      id,
      kind: one.kind,
      name: one.name,
      formerName: old && now && old.name !== now.name ? old.name : null,
      change,
      before: old,
      after: now,
      delta: a === null || b === null ? null : Math.round((b - a) * 100),
    };
  });
  // Les plus gros écarts d'abord, puis ce qui est apparu ou disparu, puis le reste.
  const weight = (r: ComparedRow) => (r.delta ? 1000 + Math.abs(r.delta) : r.change === "same" ? 0 : 500);
  return rows.sort((a, b) => weight(b) - weight(a));
}

export const differs = (row: ComparedRow) =>
  row.change !== "same" || row.formerName !== null || !!row.delta || row.before?.covered !== row.after?.covered;

/** Les totaux des seules classes et entités mesurées des deux côtés, pour ne comparer que ce qui se compare. */
export function commonTotals(rows: ComparedRow[]) {
  const common = rows.filter((r) => r.before?.covered && r.after?.covered);
  return { count: common.length, before: total(common.map((r) => r.before!)), after: total(common.map((r) => r.after!)) };
}

export function compareErrors(before: ReferenceError[], after: ReferenceError[]) {
  const old = new Set(before.map((e) => e.id));
  const now = new Set(after.map((e) => e.id));
  return [
    ...after.filter((e) => !old.has(e.id)).map((e) => ({ ...e, status: "new" as const })),
    ...before.filter((e) => !now.has(e.id)).map((e) => ({ ...e, status: "solved" as const })),
    ...after.filter((e) => old.has(e.id)).map((e) => ({ ...e, status: "still" as const })),
  ];
}
