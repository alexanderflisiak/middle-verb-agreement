"""Apply PLAN.md (version 2). Usage: analyze.py RAW_DIR OUT_DIR [--mixed MIXED_CSV]   (in tense_words/)

D = controller effect (N2) of the phrase control minus that of the object relative, in points.
Scorings: "next" = log P of the two forms at the next position (Gray's words: only families whose
V2 has one token per form in all four models); "aligned" = verb form plus copula, all families.
"""
import os
import sys

import numpy as np
import pandas as pd

sys.path.insert(0, "../mainstudy")
from stats import effect_and_influence, interval, variance  # noqa: E402

MODELS = ["gpt2", "pythia410", "qwen1.5b", "qwen3b"]


def families(sent, words, keep=None):
    f = sent[sent.words == words].drop_duplicates("family").reset_index(drop=True)
    nouns = pd.factorize(pd.concat([f.n1, f.n2, f.n3]))[0].reshape(3, -1).T
    verbs = pd.factorize(pd.concat([f.v2, f.v3]))[0].reshape(2, -1).T
    return f, nouns, verbs, len(set(f.v2) | set(f.v3)) - 1


def effect(raw, fam, words, cell, scoring, mask):
    g = raw[(raw.words == words) & (raw.cell == cell)].set_index("family").loc[fam.family]
    col = "lp" if scoring == "next" else "al"
    diff = (g[f"{col}_pl"] - g[f"{col}_sg"]).to_numpy()
    y = np.where((diff == 0) | ~mask, np.nan, (diff > 0).astype(float))
    value, u = effect_and_influence(y, fam.pattern.str[1].eq("P").to_numpy(), fam.pattern.to_numpy())
    return value, u


def split_effect(raw, fam, words, cell, scoring, mask):
    """Controller effect of N2 within a subset of families (only the patterns present there)."""
    g = raw[(raw.words == words) & (raw.cell == cell)].set_index("family").loc[fam.family[mask]]
    col = "lp" if scoring == "next" else "al"
    diff = (g[f"{col}_pl"] - g[f"{col}_sg"]).to_numpy()
    y = np.where(diff == 0, np.nan, (diff > 0).astype(float))
    pattern = fam.pattern[mask]
    return effect_and_influence(y, pattern.str[1].eq("P").to_numpy(), pattern.to_numpy())[0]


def main():
    raw_dir, out_dir = sys.argv[1], sys.argv[2]
    global MODELS
    MODELS = [m for m in MODELS if os.path.exists(f"{raw_dir}/{m}.csv.gz")]  # qwen3b was stopped
    mixed = pd.read_csv(sys.argv[4]) if len(sys.argv) > 4 else None
    sent = pd.read_csv("data/sentences.csv.gz")
    raws = {m: pd.read_csv(f"{raw_dir}/{m}.csv.gz") for m in MODELS}
    # Gray's families whose V2 has one token per form in all four models
    single = None
    for raw in raws.values():
        g = raw[(raw.words == "gray") & (raw.cell == "E_s")]
        ok = set(g.family[(g.ntok_sg == 1) & (g.ntok_pl == 1)])
        single = ok if single is None else single & ok
    data = {w: families(sent, w) for w in ("gray", "main")}
    cells, quantities = [], []
    for model, raw in raws.items():
        for scoring in ("next", "aligned"):
            D = {}
            for words, (fam, nouns, verbs, df) in data.items():
                mask = (fam.family.isin(single).to_numpy() if words == "gray" and scoring == "next"
                        else np.ones(len(fam), bool))
                for length in ("s", "l") if words == "main" else ("s",):
                    e = {k: effect(raw, fam, words, f"{k}_{length}", scoring, mask)
                         for k in ("E", "B_pres", "B_past")}
                    for k, (value, _) in e.items():
                        cells.append(dict(model=model, scoring=scoring, words=words,
                                          cell=f"{k}_{length}", effect=value, families=int(mask.sum())))
                    for tense in ("pres", "past"):
                        D[words, tense, length] = (e["E"][0] - e[f"B_{tense}"][0],
                                                   e["E"][1] - e[f"B_{tense}"][1],
                                                   max(e["E"][0], e[f"B_{tense}"][0]))
                    # D with present-tense V3, split by whether N3 has the number of N2
                    same = (fam.pattern.str[1] == fam.pattern.str[2]).to_numpy()
                    for label, part in (("N2=N3", same), ("N2!=N3", ~same)):
                        a = split_effect(raw, fam, words, f"E_{length}", scoring, mask & part)
                        b = split_effect(raw, fam, words, f"B_pres_{length}", scoring, mask & part)
                        quantities.append(dict(model=model, scoring=scoring,
                                               quantity=f"D {words} pres {length} {label}", estimate=a - b))

            def add(name, weights):
                """Linear combination of D's; the two lexicons share no word, so variances add."""
                est, var, dfs = 0.0, 0.0, []
                for words, (fam, nouns, verbs, df) in data.items():
                    u = sum((w * D[k][1] for k, w in weights.items() if k[0] == words), np.zeros(len(fam)))
                    if u.any():
                        var += variance(u, nouns, verbs)[0]
                        dfs.append(df)
                est = sum(w * D[k][0] for k, w in weights.items())
                lo95, hi95 = interval(est, var, min(dfs), 0.95)
                lo90, hi90 = interval(est, var, min(dfs), 0.90)
                quantities.append(dict(model=model, scoring=scoring, quantity=name, estimate=est,
                                       lo95=lo95, hi95=hi95, lo90=lo90, hi90=hi90))
                return est, lo95, hi95, lo90, hi90

            for k in D:
                add("D " + " ".join(k), {k: 1})
            g, p, gp, pp = [(w, t, "s") for w, t in (("main", "past"), ("gray", "pres"),
                                                     ("gray", "past"), ("main", "pres"))]
            add("gap", {g: 1, p: -1})
            add("tense part", {gp: .5, p: -.5, g: .5, pp: -.5})
            add("word part", {pp: .5, p: -.5, g: .5, gp: -.5})
            add("interaction", {g: 1, pp: -1, gp: -1, p: 1})
    q = pd.DataFrame(quantities)

    # primary rule: main words, long cells, V3 present, next-token scoring
    verdicts = []
    for model in MODELS:
        r = q[(q.model == model) & (q.scoring == "next") & (q.quantity == "D main pres l")].iloc[0]
        c = pd.DataFrame(cells)
        top = c[(c.model == model) & (c.scoring == "next") & (c.words == "main")
                & c.cell.isin(["E_l", "B_pres_l"])].effect.max()
        if abs(r.estimate) >= 10 and (r.lo95 > 0 or r.hi95 < 0):
            if mixed is None:
                verdict = "effect (mixed model pending)"
            else:
                m = mixed[mixed.model == model].iloc[0]
                agrees = np.sign(m.estimate) == np.sign(r.estimate) and (m.lo95 > 0 or m.hi95 < 0)
                verdict = "effect" if agrees else "open"
        elif -15 < r.lo90 and r.hi90 < 15 and top >= 20:
            verdict = "no effect of 15 or more"
        else:
            verdict = "open"
        verdicts.append(dict(model=model, estimate=r.estimate, lo95=r.lo95, hi95=r.hi95, verdict=verdict))
    v = pd.DataFrame(verdicts)
    up, down = (v.verdict == "effect") & (v.estimate > 0), (v.verdict == "effect") & (v.estimate < 0)
    statement = ("the second level costs" if up.sum() >= 3 and not down.any()
                 else "no cost of 15 or more" if (v.verdict == "no effect of 15 or more").sum() >= 3
                 else "the second level helps" if down.sum() >= 3 and not up.any() else "open")
    for name, table in (("cells", pd.DataFrame(cells)), ("quantities", q), ("primary", v)):
        table.round(2).to_csv(f"{out_dir}/{name}.csv", index=False)
    print(v.round(2).to_string(index=False))
    print("Statement:", statement, "| Gray families with single-token V2:", len(single))


if __name__ == "__main__":
    main()
