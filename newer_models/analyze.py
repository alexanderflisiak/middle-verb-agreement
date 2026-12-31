"""Apply the main study's rules (../mainstudy/analyze.py, unchanged) to the newer models, add the
secondary comparisons named in PLAN.md and compare with the main study's statements.
Usage: analyze.py RAW_DIR OUT_DIR MIXED_CSV   (all paths relative to this folder or absolute)
"""
import importlib.util
import os
import sys

import numpy as np
import pandas as pd

HERE = os.path.dirname(os.path.abspath(__file__))
MAIN = os.path.join(HERE, "..", "mainstudy")
raw_dir, out_dir, mixed_csv = (os.path.abspath(a) for a in sys.argv[1:4])
spec = importlib.util.spec_from_file_location("new_models", os.path.join(HERE, "models.py"))
new_models = importlib.util.module_from_spec(spec)
spec.loader.exec_module(new_models)

sys.path.insert(0, MAIN)
os.chdir(MAIN)  # the main study's script reads data/sentences.csv.gz from there
spec = importlib.util.spec_from_file_location("mainstudy_analyze", os.path.join(MAIN, "analyze.py"))
a = importlib.util.module_from_spec(spec)
spec.loader.exec_module(a)
a.MODELS = new_models.MODELS
os.makedirs(out_dir, exist_ok=True)
sys.argv = ["analyze.py", raw_dir, out_dir, "--mixed", mixed_csv]
a.main()

# secondary, fixed in PLAN.md before the run: interval only
fam = pd.read_csv("data/sentences.csv.gz").drop_duplicates("family").reset_index(drop=True)
nouns = pd.factorize(pd.concat([fam.n1, fam.n2, fam.n3]))[0].reshape(3, -1).T
verbs = pd.factorize(pd.concat([fam.v2, fam.v3]))[0].reshape(2, -1).T
df = len(set(fam.v2) | set(fam.v3)) - 1
gates = pd.read_csv(f"{out_dir}/gates.csv").set_index("model")


def first_noun(raw, cell):
    """Controller effect of N1 at V2 (same estimator, number of N1 as controller)."""
    g = raw[raw.cell == cell].set_index("family").loc[fam.family]
    diff = (g.lp_pl - g.lp_sg).to_numpy()
    y = np.where(diff == 0, np.nan, (diff > 0).astype(float))
    return a.effect_and_influence(y, fam.pattern.str[0].to_numpy() == "P", fam.pattern.to_numpy())


rows = []
for model in new_models.MODELS:
    raw = pd.read_csv(f"{raw_dir}/{model}.csv.gz")
    eff = a.cell_effects(raw, fam)
    n1 = first_noun(raw, "V2_orc_1_l")
    comparisons = {
        "third_noun": (eff["V2_pp_1_l"], eff["V2_none_1_l"], "gate"),
        "SRC_minus_phrase": (eff["V2_src_1_l"], eff["V2_pp_1_l"], "gate"),
        "N1_minus_N2_at_ORC": (n1, eff["V2_orc_1_l"], "gate_with_v3"),
    }
    for name, (plus, minus, gate) in comparisons.items():
        est, u = plus[0] - minus[0], plus[1] - minus[1]
        lo, hi = a.interval(est, a.variance(u, nouns, verbs)[0], df, 0.95)
        rows.append(dict(model=model, comparison=name, plus=plus[0], minus=minus[0], estimate=est,
                         lo95=lo, hi95=hi, passes_gate=bool(gates.loc[model, gate]),
                         differs=bool(abs(est) >= 10 and (lo > 0 or hi < 0))))
pd.DataFrame(rows).round(2).to_csv(f"{out_dir}/secondary_new.csv", index=False)

# comparison with the main study's statements
contrasts = pd.read_csv(f"{out_dir}/contrasts.csv")
table = []
for name, sign in (("P", 1), ("D", -1), ("A", 0)):
    g = contrasts[(contrasts.contrast == name) & contrasts.passes_gate]
    effect = g.verdict == "effect"
    same = (g.verdict == "no effect of 15 or more") if sign == 0 else effect & (np.sign(g.estimate) == sign)
    opposite = effect if sign == 0 else effect & (np.sign(g.estimate) == -sign)
    if opposite.any():
        result = "contradicted by at least one model"
    elif len(g) >= 2 and same.all():
        result = "holds"
    else:
        result = "not settled"
    table.append(dict(contrast=name, models_passing=len(g), same=int(same.sum()), opposite=int(opposite.sum()),
                      result=result))
pd.DataFrame(table).to_csv(f"{out_dir}/against_main_study.csv", index=False)
print(pd.DataFrame(table).to_string(index=False))
