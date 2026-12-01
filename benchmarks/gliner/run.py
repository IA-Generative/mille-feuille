"""Fait extraire les documents par GLiNER selon un réglage de parametres.json.

    python run.py <reglage>                       # sur l'échantillon
    python run.py <reglage> --complet --part 0/8  # un huitième des 6 000 documents
    python run.py --plan echantillon              # les travaux à lancer, pour la CI

À lancer avec l'environnement du worker (worker/extraction/.venv). Le réglage `worker` appelle le code de production
(`app.gliner.extract`) : c'est lui qui dit si un changement de ce fichier améliore ou dégrade l'extraction.

Les prédictions brutes vont dans resultats/brut/. Sauf indication contraire, elles sont gardées avec un seuil plancher
de 0,05 : les autres seuils s'obtiennent en filtrant (voir score.py). Les réglages `*_seuil_*` exécutent vraiment le
modèle au seuil dit, pour vérifier que ce filtrage ne trompe pas.
"""

import argparse
import gzip
import json
import os
import sys
import time
from collections import defaultdict
from pathlib import Path

ROOT = Path(__file__).parent
RAW = ROOT / "resultats" / "brut"
WORKER = ROOT.parents[1] / "worker" / "extraction"


def parameters() -> dict:
    return json.loads((ROOT / "parametres.json").read_text())


def settings_of(name: str) -> dict:
    found = parameters()
    for config in found["reglages"]:
        if config["nom"] == name:
            return {**found["defauts"], **config}
    raise SystemExit(f"Réglage inconnu : {name}")


def documents(split: str) -> list[dict]:
    return [
        json.loads(line)
        for path in sorted((ROOT / "data" / split).glob("*.jsonl"))
        for line in path.open()
    ]


def select(config: dict, split: str, complete: bool) -> list[dict]:
    """Les documents d'un jeu pour un réglage : tous, ou les premiers de chaque couple (type, variante)."""
    sizes = parameters()["echantillon"]
    seen: dict[tuple, int] = defaultdict(int)
    kept = []
    for doc in documents(split):
        long = doc["variante"] == "long"
        if config["documents"] != "tous" and long != (config["documents"] == "longs"):
            continue
        cell = (doc["type"], doc["variante"])
        if (
            complete
            or seen[cell] < sizes["longs_par_case" if long else "courts_par_case"]
        ):
            seen[cell] += 1
            kept.append(doc)
    return kept


def types_for(entities: list[dict], config: dict) -> dict[str, tuple[dict, str]]:
    """libellé envoyé au modèle -> (sa configuration, nom de l'entité)."""
    pick = {
        "prod": lambda e: (
            e["name"],
            e["long"],
        ),  # nom technique + définition détaillée de l'analyse
        "prod_courte": lambda e: (e["name"], e["short"]),
        "technique": lambda e: (e["name"], e["name"]),
        "lisible": lambda e: (e["label"], e["label"]),
        "lisible_courte": lambda e: (e["label"], e["short"]),
        "lisible_longue": lambda e: (e["label"], e["long"]),
    }[config["libelles"]]
    return {
        pick(e)[0]: ({"description": pick(e)[1], "dtype": config["valeurs"]}, e["name"])
        for e in entities
    }


_models: dict[str, object] = {}


def model(name: str):
    if name not in _models:
        from gliner2 import AutoExtractor

        _models[name] = AutoExtractor.from_pretrained(name, map_location="cpu")
    return _models[name]


def spans(found) -> list[dict]:
    """Le modèle rend une liste, ou un seul élément quand on ne demande qu'une valeur."""
    if isinstance(found, dict):
        found = [found]
    return [s for s in found or [] if isinstance(s, dict) and s.get("text", "").strip()]


def by_model(
    config: dict, docs: list[dict], entities: list[dict]
) -> tuple[dict, float]:
    found: dict[str, list] = defaultdict(list)
    seconds = 0.0
    size = config["par_appel"] or len(entities)
    for start in range(0, len(entities), size):
        types = types_for(entities[start : start + size], config)
        began = time.time()
        results = model(config["modele"]).batch_extract_entities_long(
            [d["texte"] for d in docs],
            {label: spec for label, (spec, _) in types.items()},
            batch_size=8,
            threshold=config["seuil"],
            include_confidence=True,
            include_spans=True,
            chunk_size=config["taille_morceau"],
            chunk_overlap=config["recouvrement"],
            overlap_policy=config["chevauchement"],
        )
        seconds += time.time() - began
        for doc, result in zip(docs, results, strict=True):
            for label, values in result.get("entities", {}).items():
                if label in types:
                    found[doc["id"]] += [
                        [
                            types[label][1],
                            s["text"].strip(),
                            round(float(s["confidence"]), 4),
                        ]
                        for s in spans(values)
                    ]
    return found, seconds


def by_worker(docs: list[dict], entities: list[dict]) -> tuple[dict, float]:
    """Le chemin de production : `app.gliner.extract`, avec les noms et définitions de l'analyse."""
    from app import gliner

    definitions = [
        {"name": e["name"], "definition": e["long"], "type": "texte"} for e in entities
    ]
    found = {}
    began = time.time()
    for doc in docs:
        found[doc["id"]] = [
            [name, value, round(confidence, 4)]
            for name, value, confidence, *_ in gliner.extract(doc["texte"], definitions)
        ]
    return found, time.time() - began


def run(name: str, complete: bool, part: int, parts: int) -> None:
    config = settings_of(name)
    if config["via"] == "worker":
        sys.path.insert(0, str(WORKER))
        from app.config import settings

        config |= {"modele": settings.GLINER_MODEL, "seuil": settings.GLINER_THRESHOLD}
    entities = json.loads((ROOT / "data" / "entites.json").read_text())
    RAW.mkdir(parents=True, exist_ok=True)
    mode = "complet" if complete else "echantillon"
    splits = ("dev", "test") if complete or config["verifier"] else ("dev",)
    for split in splits:
        by_type: dict[str, list[dict]] = defaultdict(list)
        for doc in select(config, split, complete)[part::parts]:
            by_type[doc["type"]].append(doc)
        rows = []
        for doc_type, docs in by_type.items():
            if config["via"] == "worker":
                found, seconds = by_worker(docs, entities[doc_type])
            else:
                found, seconds = by_model(config, docs, entities[doc_type])
            rows += [
                {
                    "id": d["id"],
                    "s": round(seconds / len(docs), 3),
                    "trouve": found.get(d["id"], []),
                }
                for d in docs
            ]
            print(
                f"{name} {split} {doc_type} : {len(docs)} documents en {seconds:.0f}s",
                flush=True,
            )
        with gzip.open(RAW / f"{name}.{split}.{part}-{parts}.jsonl.gz", "wt") as out:
            out.write(json.dumps({"reglage": config, "mode": mode}) + "\n")
            out.writelines(json.dumps(r, ensure_ascii=False) + "\n" for r in rows)


def plan(mode: str) -> list[dict]:
    found = parameters()
    if mode == "echantillon":
        return [{"reglage": c["nom"], "part": "0/1"} for c in found["reglages"]]
    parts = found["parts_en_mode_complet"]
    return [
        {"reglage": c["nom"], "part": f"{i}/{parts}"}
        for c in found["reglages"]
        if c.get("complet")
        for i in range(parts)
    ]


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    parser.add_argument("reglage", nargs="?")
    parser.add_argument("--complet", action="store_true")
    parser.add_argument("--part", default="0/1")
    parser.add_argument("--plan", choices=("echantillon", "complet"))
    args = parser.parse_args()
    if args.plan:
        print(json.dumps(plan(args.plan)))
        return
    if not args.reglage:
        parser.error("donner un réglage, ou --plan")
    import torch

    torch.set_num_threads(int(os.environ.get("GLINER_NUM_THREADS", "4")))
    part, parts = map(int, args.part.split("/"))
    run(args.reglage, args.complet, part, parts)


if __name__ == "__main__":
    main()
