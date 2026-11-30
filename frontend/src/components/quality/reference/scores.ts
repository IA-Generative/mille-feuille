import type { Counts } from "@/types/referenceSet";

const ratio = (part: number, total: number) => (total ? part / total : null);

/** Précision, rappel et F1 ; null quand il n'y a aucun cas, ce qui n'est pas un zéro. */
export function scores({ right, extra, missed }: Counts) {
  return {
    precision: ratio(right, right + extra),
    recall: ratio(right, right + missed),
    f1: ratio(2 * right, 2 * right + extra + missed),
  };
}

export const total = (rows: Counts[]): Counts =>
  rows.reduce((sum, row) => ({ right: sum.right + row.right, extra: sum.extra + row.extra, missed: sum.missed + row.missed }), {
    right: 0,
    extra: 0,
    missed: 0,
  });

export const percent = (value: number | null) => (value === null ? "—" : `${Math.round(value * 100)} %`);
