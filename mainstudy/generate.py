"""Build data/sentences.csv.gz: 2000 families x 21 cells, seed 1. Usage: generate.py"""
import numpy as np
import pandas as pd

from lexicon import ADVERBIALS, NOUNS, VERBS, plural, third_person

SEED, FAMILIES = 1, 2000
PATTERNS = [a + b + c for a in "SP" for b in "SP" for c in "SP"]  # numbers of N1, N2, N3


def families():
    rng = np.random.default_rng(SEED)
    verbs = list(VERBS)
    rows = []
    for p, pattern in enumerate(PATTERNS):
        for i in range(FAMILIES // len(PATTERNS)):
            n = [NOUNS[k] for k in rng.choice(len(NOUNS), 3, replace=False)]
            v2, v3 = (verbs[k] for k in rng.choice(len(verbs), 2, replace=False))
            rows.append(dict(family=len(rows), pattern=pattern, n1=n[0], n2=n[1], n3=n[2],
                             v2=v2, v3=v3, adv=ADVERBIALS[i % len(ADVERBIALS)]))
    return rows


def cells(f):
    """Yield (cell, position, prefix, singular choice, plural choice) for one family."""
    n1, n2, n3 = (plural(f[k]) if x == "P" else f[k]
                  for k, x in zip(("n1", "n2", "n3"), f["pattern"]))
    past = VERBS[f["v3"]]
    v2 = (f["v2"], third_person(f["v2"]))[::-1]  # (singular, plural)
    v3 = (third_person(f["v3"]), f["v3"])
    adv = f["adv"]
    heads = {}
    for that in (0, 1):
        t = "that " if that else ""
        heads[f"pp_{that}"] = f"The {n1} {t}the {n2} near the {n3}"
        heads[f"orc_{that}"] = f"The {n1} {t}the {n2} {t}the {n3} {past}"
        heads[f"none_{that}"] = f"The {n1} {t}the {n2}"
    heads["outer_1"] = f"The {n1} that the {n2} the {n3} {past}"
    heads["inner_1"] = f"The {n1} the {n2} that the {n3} {past}"
    heads["src_1"] = f"The {n1} that the {n2} that {past} the {n3}"
    for key, head in heads.items():
        struct, that = key.split("_")
        lengths = ("l",) if struct in ("outer", "inner", "src") else ("s", "l")
        for length in lengths:
            prefix = f"{head} {adv}" if length == "l" else head
            yield f"V2_{struct}_{that}_{length}", "V2", prefix, v2[0], v2[1]
    for that in (0, 1):
        t = "that " if that else ""
        yield f"V3_orc_{that}", "V3", f"The {n1} {t}the {n2} {t}the {n3}", v3[0], v3[1]
        for struct in ("pp", "orc"):
            v2_correct = v2[1] if f["pattern"][1] == "P" else v2[0]
            yield (f"COP_{struct}_{that}_l", "COP", f"{heads[f'{struct}_{that}']} {adv} {v2_correct}",
                   "is", "are")


def build():
    rows = []
    for f in families():
        for cell, position, prefix, sg, pl in cells(f):
            rows.append(dict(f, cell=cell, position=position, prefix=prefix, sg=sg, pl=pl))
    return pd.DataFrame(rows)


if __name__ == "__main__":
    out = build()
    out.to_csv("data/sentences.csv.gz", index=False, compression={"method": "gzip", "mtime": 0})
    print(len(out), "prompts,", out.cell.nunique(), "cells")
