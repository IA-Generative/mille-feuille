"""Calcule les métriques des prédictions de resultats/brut/ : RAPPORT.md, metriques.csv, historique.csv et
resume.json dans resultats/<mode>/.

    python3 score.py [--commit abc1234]

Comptage par document et par entité, sur les valeurs distinctes :
- rappel : part des valeurs attendues qui sont rendues ; précision : part des valeurs rendues qui sont attendues ;
- « strict » : même texte (casse, espaces, civilité et ponctuation de bord ignorés) ; « large » : l'une contient
  l'autre, ou la moitié des mots sont communs (utile pour les phrases) ;
- fausses alertes : part des entités absentes d'un document pour lesquelles quelque chose est tout de même rendu.
"""

import argparse
import csv
import gzip
import json
import re
from collections import defaultdict
from datetime import date
from functools import lru_cache
from pathlib import Path

ROOT = Path(__file__).parent
RESULTS = ROOT / "resultats"
THRESHOLDS = (0.1, 0.2, 0.3, 0.4, 0.5, 0.6, 0.7, 0.8, 0.9)


@lru_cache(maxsize=None)
def norm(value: str) -> str:
    text = " ".join(value.casefold().split())
    text = re.sub(r"^(m\.|mme|monsieur|madame|maître|me)\s+", "", text)
    return text.strip(" .,;:|\"'«»()")


@lru_cache(maxsize=None)
def loose(found: str, expected: str) -> bool:
    a, b = norm(found), norm(expected)
    if not a or not b:
        return False
    wa, wb = set(a.split()), set(b.split())
    if (a in b or b in a) and min(len(a), len(b)) >= 0.5 * max(len(a), len(b)):
        return True
    return len(wa & wb) >= 0.5 * len(wa | wb)


def load() -> tuple[dict, dict, dict, str]:
    entities = json.loads((ROOT / "data" / "entites.json").read_text())
    docs = {}
    for path in (ROOT / "data").glob("*/*.jsonl"):
        for line in path.open():
            d = json.loads(line)
            truth = {
                name: {norm(v) for v in values} for name, values in d["attendu"].items()
            }
            docs[d["id"]] = {
                "type": d["type"],
                "variant": d["variante"],
                "truth": truth,
            }
    runs, parts, modes = {}, defaultdict(set), set()
    for path in sorted((RESULTS / "brut").glob("*.jsonl.gz")):
        name, split, part = path.name.removesuffix(".jsonl.gz").rsplit(".", 2)
        with gzip.open(path, "rt") as lines:
            header = json.loads(next(lines))
            run = runs.setdefault(
                (name, split), {"config": header["reglage"], "rows": []}
            )
            run["rows"] += [json.loads(line) for line in lines]
        modes.add(header["mode"])
        parts[(name, split)].add(tuple(map(int, part.split("-"))))
    if len(modes) != 1:
        raise SystemExit(
            f"resultats/brut/ doit contenir un seul mode, pas {sorted(modes)}"
        )
    for key, found in parts.items():
        # Un réglage incomplet fausserait la comparaison : on l'écarte.
        if len(found) != next(iter(found))[1]:
            del runs[key]
    return entities, docs, runs, modes.pop()


class Count:
    __slots__ = (
        "expected",
        "hit",
        "hit_l",
        "found",
        "right",
        "right_l",
        "absent",
        "alarm",
    )

    def __init__(self):
        for name in self.__slots__:
            setattr(self, name, 0)

    def add(self, other):
        for name in self.__slots__:
            setattr(self, name, getattr(self, name) + getattr(other, name))

    def metrics(self) -> dict:
        def f1(p, r):
            return 2 * p * r / (p + r) if p + r else 0.0

        r, p = (
            self.hit / self.expected if self.expected else 0,
            self.right / self.found if self.found else 0,
        )
        rl, pl = (
            self.hit_l / self.expected if self.expected else 0,
            self.right_l / self.found if self.found else 0,
        )
        return {
            "precision": round(p, 4),
            "rappel": round(r, 4),
            "f1": round(f1(p, r), 4),
            "precision_large": round(pl, 4),
            "rappel_large": round(rl, 4),
            "f1_large": round(f1(pl, rl), 4),
            "fausses_alertes": round(self.alarm / self.absent, 4)
            if self.absent
            else "",
            "attendues": self.expected,
            "rendues": self.found,
        }


def count(expected: set, found: set) -> Count:
    c = Count()
    c.expected, c.found = len(expected), len(found)
    c.hit = len(expected & found)
    c.right = c.hit
    c.hit_l = sum(any(loose(f, e) for f in found) for e in expected)
    c.right_l = sum(any(loose(f, e) for e in expected) for f in found)
    if not expected:
        c.absent, c.alarm = 1, int(bool(found))
    return c


def counts(run, entities, docs, threshold) -> list[tuple[str, str, str, str, Count]]:
    """(type, variante, entité, famille, comptage) pour chaque couple document × entité."""
    out = []
    for row in run["rows"]:
        doc = docs[row["id"]]
        found = defaultdict(set)
        for name, value, confidence in row["trouve"]:
            if confidence >= threshold:
                found[name].add(norm(value))
        for entity in entities[doc["type"]]:
            name = entity["name"]
            out.append(
                (
                    doc["type"],
                    doc["variant"],
                    name,
                    entity["family"],
                    count(doc["truth"].get(name, set()), found[name]),
                )
            )
    return out


def total(items, key=lambda item: "tout") -> dict[str, Count]:
    groups: dict[str, Count] = defaultdict(Count)
    for item in items:
        groups[key(item)].add(item[4])
    return groups


SCOPES = {
    "tout": lambda i: "tout",
    "famille": lambda i: i[3],
    "variante": lambda i: i[1],
    "type": lambda i: i[0],
    "entite": lambda i: f"{i[0]}.{i[2]}",
}


def pct(value) -> str:
    return "—" if value == "" else f"{value:.0%}"


def table(header: list[str], rows: list[list]) -> str:
    lines = ["| " + " | ".join(header) + " |", "|" + "---|" * len(header)]
    return (
        "\n".join(
            lines + ["| " + " | ".join(str(c) for c in row) + " |" for row in rows]
        )
        + "\n"
    )


def main() -> None:
    parser = argparse.ArgumentParser(
        description="Métriques des prédictions de resultats/brut/."
    )
    parser.add_argument("--commit", default="")
    args = parser.parse_args()
    entities, docs, runs, mode = load()
    out = RESULTS / mode
    out.mkdir(parents=True, exist_ok=True)
    records, overall, detail = [], {}, {}
    for (name, split), run in runs.items():
        floor = run["config"]["seuil"]
        thresholds = [t for t in THRESHOLDS if t >= floor] if floor <= 0.05 else [floor]
        seconds = sum(r["s"] for r in run["rows"]) / len(run["rows"])
        best_threshold, best_f1 = thresholds[0], -1.0
        for threshold in thresholds:
            items = counts(run, entities, docs, threshold)
            for scope, key in list(SCOPES.items())[:3]:
                for value, c in total(items, key).items():
                    records.append(
                        {
                            "reglage": name,
                            "jeu": split,
                            "seuil": threshold,
                            "portee": scope,
                            "cle": value,
                            "documents": len(run["rows"]),
                            "s_par_doc": round(seconds, 3),
                            **c.metrics(),
                        }
                    )
            overall[(name, split, threshold)] = total(items)["tout"].metrics() | {
                "s": seconds,
                "n": len(run["rows"]),
            }
            detail[(name, split, threshold)] = items
            if overall[(name, split, threshold)]["f1"] > best_f1:
                best_threshold, best_f1 = (
                    threshold,
                    overall[(name, split, threshold)]["f1"],
                )
        # Le détail par type et par entité seulement au meilleur seuil : le fichier reste lisible.
        for scope in ("type", "entite"):
            for value, c in total(
                detail[(name, split, best_threshold)], SCOPES[scope]
            ).items():
                records.append(
                    {
                        "reglage": name,
                        "jeu": split,
                        "seuil": best_threshold,
                        "portee": scope,
                        "cle": value,
                        "documents": len(run["rows"]),
                        "s_par_doc": round(seconds, 3),
                        **c.metrics(),
                    }
                )
    with (out / "metriques.csv").open("w", newline="") as target:
        writer = csv.DictWriter(
            target, fieldnames=list(records[0]), lineterminator="\n"
        )
        writer.writeheader()
        writer.writerows(records)

    def best(name, split):
        found = [
            (m["f1"], t) for (n, s, t), m in overall.items() if (n, s) == (name, split)
        ]
        return max(found)[1] if found else None

    def line(name, split, threshold):
        m = overall[(name, split, threshold)]
        return [
            name,
            threshold,
            pct(m["rappel"]),
            pct(m["precision"]),
            pct(m["f1"]),
            pct(m["f1_large"]),
            pct(m["fausses_alertes"]),
            f"{m['s']:.2f}",
            m["n"],
        ]

    head = [
        "réglage",
        "seuil",
        "rappel",
        "précision",
        "F1",
        "F1 large",
        "fausses alertes",
        "s/doc",
        "documents",
    ]
    text = [
        f"# Mesures GLiNER — {mode}\n",
        f"Générées par score.py le {date.today().isoformat()}"
        + (f", commit {args.commit}" if args.commit else "")
        + ". Jeux fictifs. `s/doc` dépend de la machine : à comparer entre réglages, pas dans l'absolu.\n",
    ]

    # Ce que fait le code de production, comparé à la mesure précédente.
    previous = out / "resume.json"
    before = json.loads(previous.read_text())["worker"] if previous.exists() else {}
    summary, rows = {}, []
    for split in ("dev", "test"):
        if ("worker", split) not in runs:
            continue
        m = overall[("worker", split, runs[("worker", split)]["config"]["seuil"])]
        summary[split] = {
            k: m[k]
            for k in ("rappel", "precision", "f1", "f1_large", "fausses_alertes", "n")
        }
        for label, key in (
            ("rappel", "rappel"),
            ("précision", "precision"),
            ("F1", "f1"),
            ("fausses alertes", "fausses_alertes"),
        ):
            old = before.get(split, {}).get(key, "")
            delta = (
                "—"
                if old == "" or m[key] == ""
                else f"{(m[key] - old) * 100:+.1f} points"
            )
            rows.append([split, label, pct(old), pct(m[key]), delta])
    if rows:
        text += [
            "\n## Le code de production (`worker/extraction/app/gliner.py`)\n",
            table(["jeu", "mesure", "précédente", "actuelle", "écart"], rows),
        ]
    expected = {
        c["nom"]
        for c in json.loads((ROOT / "parametres.json").read_text())["reglages"]
        if mode == "echantillon" or c.get("complet")
    }
    missing = sorted(expected - {n for n, _ in runs})
    if missing:
        text.append(
            f"\n**Réglages sans résultat (travail en échec) :** {', '.join(missing)}\n"
        )
    for split, title in (
        ("test", "Vérification sur le jeu test"),
        ("dev", "Comparaison des réglages sur le jeu dev"),
    ):
        names = sorted({n for n, s, _ in overall if s == split})
        if not names:
            continue
        for long, kind in ((False, "documents courts"), (True, "documents longs")):
            chosen = [
                n
                for n in names
                if (runs[(n, split)]["config"]["documents"] == "longs") == long
            ]
            if not chosen:
                continue
            rows = sorted(
                (line(n, split, best(n, split)) for n in chosen),
                key=lambda r: -float(r[4].rstrip("%")),
            )
            text += [
                f"\n## {title}, {kind} — meilleur seuil de chaque réglage\n",
                table(head, rows),
            ]
            fixed = [line(n, split, 0.5) for n in chosen if (n, split, 0.5) in overall]
            if fixed:
                text += ["\n### Les mêmes au seuil actuel (0,5)\n", table(head, fixed)]

    for split in ("dev", "test"):
        for name in ("worker", "prod", "lisible"):
            if (name, split) not in runs or runs[(name, split)]["config"][
                "seuil"
            ] > 0.05:
                continue
            text += [
                f"\n## Effet du seuil — {name}, {split}\n",
                table(
                    head,
                    [
                        line(name, split, t)
                        for t in THRESHOLDS
                        if (name, split, t) in overall
                    ],
                ),
            ]

    reference = [
        (n, s) for n, s in (("prod", "test"), ("lisible", "test")) if (n, s) in runs
    ] or [(n, "dev") for n in ("prod", "lisible") if (n, "dev") in runs]
    for scope, title in (
        ("famille", "famille d'entité"),
        ("variante", "variante de document"),
        ("type", "type de document"),
        ("entite", "entité"),
    ):
        for name, split in reference:
            threshold = best(name, split)
            groups = total(detail[(name, split, threshold)], SCOPES[scope])
            rows = []
            for key, c in sorted(groups.items(), key=lambda kv: kv[1].metrics()["f1"]):
                m = c.metrics()
                rows.append(
                    [
                        key,
                        pct(m["rappel"]),
                        pct(m["precision"]),
                        pct(m["f1"]),
                        pct(m["f1_large"]),
                        pct(m["fausses_alertes"]),
                        m["attendues"],
                    ]
                )
            text += [
                f"\n## Par {title} — {name}, {split}, seuil {threshold}\n",
                table(
                    [
                        "clé",
                        "rappel",
                        "précision",
                        "F1",
                        "F1 large",
                        "fausses alertes",
                        "attendues",
                    ],
                    rows,
                ),
            ]

    # Un seuil par entité, choisi sur dev et vérifié sur test.
    for name in ("prod", "lisible"):
        if (name, "dev") not in runs or (name, "test") not in runs:
            continue
        per_threshold = {
            t: total(detail[(name, "dev", t)], SCOPES["entite"]) for t in THRESHOLDS
        }
        chosen = {
            k: max(
                THRESHOLDS,
                key=lambda t: (per_threshold[t][k].metrics()["f1"], -abs(t - 0.5)),
            )
            for k in per_threshold[0.5]
        }
        mixed = Count()
        for t in THRESHOLDS:
            for item in detail[(name, "test", t)]:
                if chosen[SCOPES["entite"](item)] == t:
                    mixed.add(item[4])
        one = best(name, "dev")
        rows = []
        for label, m in (
            (f"seuil unique {one}", overall[(name, "test", one)]),
            ("un seuil par entité", mixed.metrics()),
        ):
            rows.append(
                [
                    label,
                    pct(m["rappel"]),
                    pct(m["precision"]),
                    pct(m["f1"]),
                    pct(m["fausses_alertes"]),
                ]
            )
        text += [
            f"\n## Seuil unique ou par entité — {name}, choisi sur dev, mesuré sur test\n",
            table(["méthode", "rappel", "précision", "F1", "fausses alertes"], rows),
        ]
        (out / f"seuils_par_entite_{name}.json").write_text(
            json.dumps(chosen, indent=1, ensure_ascii=False) + "\n"
        )

    # Une ligne par mesure : l'évolution reste lisible sans fouiller dans git.
    history = out / "historique.csv"
    columns = [
        "date",
        "commit",
        "reglage",
        "jeu",
        "seuil",
        "rappel",
        "precision",
        "f1",
        "f1_large",
        "fausses_alertes",
        "documents",
    ]
    new = not history.exists()
    with history.open("a", newline="") as target:
        writer = csv.writer(target, lineterminator="\n")
        if new:
            writer.writerow(columns)
        for (name, split, threshold), m in sorted(overall.items()):
            floor = runs[(name, split)]["config"]["seuil"]
            kept = (
                floor
                if floor > 0.05
                else max(
                    (t for n, sp, t in overall if (n, sp) == (name, split)),
                    key=lambda t: overall[(name, split, t)]["f1"],
                )
            )
            if threshold == kept:
                writer.writerow(
                    [
                        date.today().isoformat(),
                        args.commit,
                        name,
                        split,
                        threshold,
                        m["rappel"],
                        m["precision"],
                        m["f1"],
                        m["f1_large"],
                        m["fausses_alertes"],
                        m["n"],
                    ]
                )
    previous.write_text(
        json.dumps(
            {
                "commit": args.commit,
                "date": date.today().isoformat(),
                "worker": summary,
            },
            indent=1,
        )
        + "\n"
    )
    (out / "RAPPORT.md").write_text("\n".join(text).rstrip() + "\n")
    print(f"{len(runs)} fichiers, {len(records)} lignes de métriques")


if __name__ == "__main__":
    main()
