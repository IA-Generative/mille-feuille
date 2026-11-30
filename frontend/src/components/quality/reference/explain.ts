// Les chiffres dits en phrases. Calculées, pas rédigées par un modèle : elles ne disent que ce que les comptes montrent,
// et n'attribuent jamais un écart à une cause.
import { commonTotals, compareErrors, compareRows, type ComparedRow } from "@/components/quality/reference/compare";
import { percent, scores, total } from "@/components/quality/reference/scores";
import type { Measure } from "@/types/referenceSet";

export interface Explanation {
  /** La phrase à retenir. */
  headline: string;
  groups: { title: string; lines: string[] }[];
}

/** En dessous, un seul cas déplace le taux de plus de dix points. */
const FEW = 10;

const s = (n: number) => (n > 1 ? "s" : "");
const group = (title: string, lines: string[]) => (lines.length ? [{ title, lines }] : []);

export function explainMeasure(measure: Measure): Explanation {
  const covered = measure.scores.filter((row) => row.covered);
  const all = total(covered);
  const expected = all.right + all.missed;
  if (!expected && !all.extra) return { headline: "Aucun cas à mesurer pour le moment.", groups: [] };
  const weak = covered
    .filter((row) => row.missed || row.extra)
    .sort((a, b) => (scores(a).f1 ?? 1) - (scores(b).f1 ?? 1))
    .slice(0, 3)
    .map((row) => {
      const parts = [
        ...(row.missed ? [`${row.missed} manqué${s(row.missed)} sur ${row.right + row.missed}`] : []),
        ...(row.extra ? [`${row.extra} en trop`] : []),
      ];
      return `${row.name} : ${parts.join(", ")}.`;
    });
  return {
    headline:
      `Sur ${expected} résultat${s(expected)} attendu${s(expected)}, la version ${measure.analyseVersion} en trouve ${all.right} ` +
      `et en manque ${all.missed}. Elle en propose aussi ${all.extra} qui ne ${all.extra > 1 ? "sont" : "est"} pas attendu${s(all.extra)}.`,
    groups: [
      ...group("Là où elle se trompe le plus", weak),
      ...group(
        "À lire avec prudence (peu de cas)",
        covered.filter((row) => row.right + row.missed < FEW).map((row) => `${row.name} : ${row.right + row.missed} cas attendus.`),
      ),
      ...group(
        "Pas encore mesuré",
        measure.scores.filter((row) => !row.covered).map((row) => `${row.name} : aucune page relue depuis son ajout.`),
      ),
    ],
  };
}

function moved(row: ComparedRow): string {
  const [a, b] = [row.before!, row.after!];
  const count = (diff: number, what: string) =>
    diff ? [`${Math.abs(diff)} ${what} ${diff > 0 ? "de plus" : "de moins"}`] : [];
  const parts = [
    ...count(b.missed - a.missed, `manqué${s(Math.abs(b.missed - a.missed))}`),
    ...count(b.extra - a.extra, "en trop"),
  ];
  const note = row.change === "modified" ? " Sa définition a aussi changé." : "";
  const few = b.right + b.missed < FEW ? " Peu de cas." : "";
  return `${row.name} : ${percent(scores(a).f1)} → ${percent(scores(b).f1)} (${parts.join(", ")}).${note}${few}`;
}

export function explainComparison(before: Measure, after: Measure): Explanation {
  const rows = compareRows(before.scores, after.scores);
  const common = commonTotals(rows);
  const [old, now] = [before.analyseVersion, after.analyseVersion];
  const better = rows.filter((r) => (r.delta ?? 0) > 0);
  const worse = rows.filter((r) => (r.delta ?? 0) < 0);
  const errors = compareErrors(before.errors, after.errors);
  const fresh = errors.filter((e) => e.status === "new").length;
  const solved = errors.filter((e) => e.status === "solved").length;

  let headline = "Rien ne se compare : les deux versions n'ont aucune classe ni entité mesurée en commun.";
  if (common.count) {
    const [a, b] = [scores(common.before).f1, scores(common.after).f1];
    const diff = Math.round(((b ?? 0) - (a ?? 0)) * 100);
    const verdict = diff > 0 ? "fait mieux que" : diff < 0 ? "fait moins bien que" : "fait jeu égal avec";
    const nuance = diff > 0 && worse.length ? " dans l'ensemble, mais pas partout" : "";
    const expected = common.after.right + common.after.missed;
    headline =
      `${now} ${verdict} ${old}${nuance} : sur ce qu'elles ont en commun, ${now} trouve ${common.after.right} des ` +
      `${expected} résultats attendus (${old} : ${common.before.right}) et en propose ${common.after.extra} en trop ` +
      `(${old} : ${common.before.extra}).`;
  }

  const apart = rows
    .filter((r) => !(r.before?.covered && r.after?.covered))
    .map((r) => {
      if (r.change === "removed") return `${r.name} : retirée dans ${now}.`;
      if (!r.after?.covered) return `${r.name} : aucune page relue depuis son ajout.`;
      return `${r.name} : n'existait pas dans ${old}.`;
    });

  return {
    headline,
    groups: [
      ...group("Ce qui progresse", better.map(moved)),
      ...group("Ce qui recule", worse.map(moved)),
      ...group(
        "Les erreurs",
        fresh || solved
          ? [`${solved} résolue${s(solved)}, ${fresh} nouvelle${s(fresh)} : le détail est plus bas.`]
          : ["Les mêmes dans les deux versions."],
      ),
      ...group("Hors de la comparaison", apart),
    ],
  };
}
