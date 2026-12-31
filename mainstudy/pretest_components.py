"""Variance components of two paired contrasts in the exploratory pretest, to plan precision."""
import sys

import numpy as np
import pandas as pd

from stats import effect_and_influence, variance

RAW = "../pretest/results/raw"


def load(model, cond):
    t = pd.read_csv(f"{RAW}/{model}_{cond}.csv.gz")
    return {cp: g.set_index("family_id").sort_index() for cp, g in t.groupby("checkpoint")}


rows = []
for model in ["gpt2", "pythia410", "qwen1.5b", "qwen3b"]:
    d = {c: load(model, c) for c in "ABE"}
    e = d["E"]["V2"]
    w = d["B"]["COPULA"].prefix.str.split().loc[e.index]
    nouns = pd.factorize(pd.concat([w.str[i].str.rstrip("s") for i in (1, 4, 7)]))[0]
    nouns = nouns.reshape(3, -1).T
    verbs = pd.factorize(pd.concat([w.str[i].str.rstrip("s") for i in (9, 8)]))[0].reshape(2, -1).T  # V2, V3
    pattern = e.nums.to_numpy()
    plural = np.array([p[1] == "P" for p in pattern])
    res = {}
    for c in "ABE":
        delta = d[c]["V2"].delta32.loc[e.index].to_numpy()  # good minus bad
        y = np.where(delta == 0, np.nan, ((delta > 0) == plural).astype(float))
        res[c] = effect_and_influence(y, plural, pattern)
    for name, (a, b) in {"B-A": ("B", "A"), "E-B": ("E", "B")}.items():
        est = res[a][0] - res[b][0]
        total, parts = variance(res[a][1] - res[b][1], nouns, verbs)
        # word parts shrink with the number of words (20 -> 200 nouns, 15 -> 62 verbs)
        planned = (parts["family"] + max(parts["noun"], 0) * 20 / 200
                   + max(parts["verb"], 0) * 15 / 62)
        rows.append(dict(model=model, contrast=name, estimate=round(est, 1),
                         se_now=round(total ** 0.5, 1),
                         **{f"part_{k}": round(v, 1) for k, v in parts.items()},
                         se_planned=round(planned ** 0.5, 1)))
out = pd.DataFrame(rows)
print(out.to_string(index=False))
out.to_csv(sys.argv[1] if len(sys.argv) > 1 else "results/pretest_components.csv", index=False)
