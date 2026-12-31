"""Apply the fixed rules of PLAN.md. Usage: analyze.py RAW_DIR OUT_DIR [--mixed MIXED_CSV]

Writes cells.csv (controller effects), contrasts.csv (estimates, intervals, per-model verdict),
gates.csv and summary.csv (across models). Without the mixed-model file an "effect" is
reported as "effect (mixed model pending)".
"""
import sys

import numpy as np
import pandas as pd

from models import MODELS
from stats import effect_and_influence, interval, variance

CONTROLLER = {"V2": 1, "V3": 2, "COP": 0}
MAIN = [f"V2_{s}_{t}_{n}" for s in ("pp", "orc") for t in (0, 1) for n in ("s", "l")]


def mean_of(plus, minus):
    w = {c: 1 / len(plus) for c in plus}
    w.update({c: -1 / len(minus) for c in minus})
    return w


CONTRASTS = {
    "P": mean_of([c for c in MAIN if "_1_" in c], [c for c in MAIN if "_0_" in c]),
    "D": mean_of(["V2_orc_1_l"], ["V2_pp_1_l"]),
    "A": mean_of(["V2_pp_1_l", "V2_orc_1_l"], ["V2_pp_1_s", "V2_orc_1_s"]),
    "PxD": {"V2_orc_1_l": 1, "V2_orc_0_l": -1, "V2_pp_1_l": -1, "V2_pp_0_l": 1},
    "A_no_N3": mean_of(["V2_none_1_l"], ["V2_none_1_s"]),
    "ORC_minus_SRC": mean_of(["V2_orc_1_l"], ["V2_src_1_l"]),
    "D_without_that": mean_of(["V2_orc_0_l"], ["V2_pp_0_l"]),
    "outer_minus_inner": mean_of(["V2_outer_1_l"], ["V2_inner_1_l"]),
}
PRIMARY = ["P", "D", "A", "PxD"]


def cell_effects(raw, fam):
    out = {}
    for cell, g in raw.groupby("cell"):
        g = g.set_index("family").loc[fam.family]
        pos = cell.split("_")[0]
        plural = fam.pattern.str[CONTROLLER[pos]].to_numpy() == "P"
        diff = (g.lp_pl - g.lp_sg).to_numpy()
        y = np.where(diff == 0, np.nan, (diff > 0).astype(float))
        out[cell] = effect_and_influence(y, plural, fam.pattern.to_numpy())
    return out


def verdict(est, lo95, hi95, lo90, hi90, max_cell, mixed, primary):
    if abs(est) >= 10 and (lo95 > 0 or hi95 < 0):
        if not primary:
            return "effect (secondary, interval only)"
        if mixed is None:
            return "effect (mixed model pending)"
        sign_ok = np.sign(mixed["estimate"]) == np.sign(est)
        excludes_0 = mixed["lo95"] > 0 or mixed["hi95"] < 0
        return "effect" if sign_ok and excludes_0 else "open"
    if -15 < lo90 and hi90 < 15 and max_cell >= 20:
        return "no effect of 15 or more"
    return "open"


def main():
    raw_dir, out_dir = sys.argv[1], sys.argv[2]
    mixed = pd.read_csv(sys.argv[4]) if len(sys.argv) > 4 else None
    fam = pd.read_csv("data/sentences.csv.gz").drop_duplicates("family").reset_index(drop=True)
    nouns = pd.factorize(pd.concat([fam.n1, fam.n2, fam.n3]))[0].reshape(3, -1).T
    verbs = pd.factorize(pd.concat([fam.v2, fam.v3]))[0].reshape(2, -1).T
    df = len(set(fam.v2) | set(fam.v3)) - 1
    cells, contrasts, gates = [], [], []
    for model in MODELS:
        eff = cell_effects(pd.read_csv(f"{raw_dir}/{model}.csv.gz"), fam)
        for cell, (est, u) in eff.items():
            lo, hi = interval(est, variance(u, nouns, verbs)[0], df, 0.95)
            cells.append(dict(model=model, cell=cell, effect=est, lo95=lo, hi95=hi))
        gate = all(eff[c][0] >= 50 for c in ("COP_pp_1_l", "COP_orc_1_l", "V2_none_1_l"))
        gate_v3 = gate and eff["V3_orc_1"][0] >= 50
        gates.append(dict(model=model, gate=gate, gate_with_v3=gate_v3))
        for name, weights in CONTRASTS.items():
            est = sum(w * eff[c][0] for c, w in weights.items())
            u = sum(w * eff[c][1] for c, w in weights.items())
            v = variance(u, nouns, verbs)[0]
            lo95, hi95 = interval(est, v, df, 0.95)
            lo90, hi90 = interval(est, v, df, 0.90)
            m = None
            if mixed is not None:
                hit = mixed[(mixed.model == model) & (mixed.contrast == name)]
                m = hit.iloc[0].to_dict() if len(hit) else None
            passes = gate_v3 if name in ("D", "PxD", "ORC_minus_SRC", "D_without_that") else gate
            contrasts.append(dict(model=model, contrast=name, primary=name in PRIMARY, estimate=est,
                                  lo95=lo95, hi95=hi95, lo90=lo90, hi90=hi90, passes_gate=passes,
                                  verdict=verdict(est, lo95, hi95, lo90, hi90,
                                                  max(eff[c][0] for c in weights), m,
                                                  name in PRIMARY)))
    contrasts = pd.DataFrame(contrasts)
    summary = []
    for name in PRIMARY:
        g = contrasts[(contrasts.contrast == name) & contrasts.passes_gate]
        n = len(g)
        statement = "no statement (fewer than four models pass)"
        if n >= 4:
            statement = "open"
            # "effect" needs the mixed model; a pending verdict never counts
            up = (g.verdict == "effect") & (g.estimate > 0)
            down = (g.verdict == "effect") & (g.estimate < 0)
            none = g.verdict == "no effect of 15 or more"
            for label, hits, against in (("positive effect", up, down), ("negative effect", down, up),
                                         ("no effect of 15 or more", none, none & False)):
                if hits.sum() >= 2 * n / 3 and not against.any():
                    statement = label
        summary.append(dict(contrast=name, models_passing=n, statement=statement))
    for name, table in (("cells", pd.DataFrame(cells)), ("contrasts", contrasts),
                        ("gates", pd.DataFrame(gates)), ("summary", pd.DataFrame(summary))):
        table.round(2).to_csv(f"{out_dir}/{name}.csv", index=False)
    print(pd.DataFrame(summary).to_string(index=False))


if __name__ == "__main__":
    main()
