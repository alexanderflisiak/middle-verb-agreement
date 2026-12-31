#!/usr/bin/env python3
"""Evaluate the pretest exactly as fixed in PLAN.md.

Usage: analyze_pretest.py SCORE_DIR GRAY_MASTER_CSV RESULT_DIR
"""
import sys

import numpy as np
import pandas as pd

MODELS = ["gpt2", "pythia410", "qwen1.5b", "qwen3b"]
GRAY = {"gpt2": "gpt2", "pythia410": "pythia410", "qwen1.5b": "qwen25_1.5b", "qwen3b": "qwen25_3b"}
NNOUNS = {"A": 3, "B": 3, "C": 2, "D": 2, "E": 3}
B_RES, SEED = 10_000, 1


def boot(df, cond, cp, noun, fams, idx):
    """Effect of noun (0..2) on plural choice; point value and bootstrap draws.

    The controller is noun 2 at V2 and noun 1 at COPULA; noun 3 at V3.
    """
    ctrl = {"V3": 2, "V2": 1, "COPULA": 0}[cp]
    g = df[df.checkpoint == cp].set_index("family_id").loc[fams]
    nums = g.nums.to_numpy(dtype=str)
    delta = g.delta32.to_numpy()
    plural = ((np.array([n[ctrl] for n in nums]) == "P") == (delta > 0)).astype(float)
    keep = (delta != 0).astype(float)
    k = NNOUNS[cond]
    patterns = sorted({n[:k] for n in nums})
    code = np.array([patterns.index(n[:k]) for n in nums])
    onehot = np.eye(len(patterns))[code]
    sign = np.array([1.0 if p[noun] == "P" else -1.0 for p in patterns]) / (len(patterns) / 2)

    def effect(weights):  # weights: draws x families
        return (weights @ (onehot * (plural * keep)[:, None]) / (weights @ (onehot * keep[:, None]))) @ sign

    point = effect(np.ones((1, len(fams))))[0]
    return point, effect(idx)


def main():
    score_dir, gray_csv, res = sys.argv[1:4]
    data = {(m, c): pd.read_csv(f"{score_dir}/{m}_{c}.csv") for m in MODELS for c in NNOUNS}
    fams = sorted(data["gpt2", "A"].family_id.unique())
    n = len(fams)
    rng = np.random.default_rng(SEED)
    # family resample counts, shared by all conditions and models (paired differences)
    draws = np.stack([np.bincount(rng.integers(0, n, n), minlength=n) for _ in range(B_RES)]).astype(float)

    effects, store = [], {}
    for m in MODELS:
        for c, k in NNOUNS.items():
            cps = ["V3", "V2", "COPULA"] if c in "AB" else ["V2", "COPULA"]
            for cp in cps:
                for noun in range(k):
                    point, d = boot(data[m, c], c, cp, noun, fams, draws)
                    store[m, c, cp, noun] = (point, d)
                    lo, hi = np.percentile(d, [2.5, 97.5])
                    effects.append((m, c, cp, f"N{noun + 1}", 100 * point, 100 * lo, 100 * hi))
    pd.DataFrame(effects, columns=["model", "condition", "checkpoint", "noun", "effect", "lo", "hi"]).to_csv(
        f"{res}/effects.csv", index=False, float_format="%.1f")

    def diff(m, a, b, noun):
        pa, da = store[m, a[0], a[1], noun]
        pb, db = store[m, b[0], b[1], noun]
        lo, hi = np.percentile(da - db, [2.5, 97.5])
        return 100 * (pa - pb), 100 * lo, 100 * hi

    rows = []
    for m in MODELS:
        gate_c = 100 * store[m, "C", "COPULA", 0][0]
        gate_d = 100 * store[m, "D", "COPULA", 0][0]
        v3b = 100 * store[m, "B", "V3", 2][0]
        gain = diff(m, ("B", "V2"), ("A", "V2"), 1)
        second = diff(m, ("E", "V2"), ("B", "V2"), 1)
        n1 = diff(m, ("B", "V2"), ("A", "V2"), 0)
        gate = gate_c >= 50 and gate_d >= 50
        rows.append(dict(model=m, gate_C=gate_c, gate_D=gate_d, gate=gate, V3_B=v3b,
                         B_minus_A=gain[0], BA_lo=gain[1], BA_hi=gain[2], Q1=gate and gain[0] >= 20 and gain[1] > 0,
                         E_minus_B=second[0], EB_lo=second[1], EB_hi=second[2], Q2_interpretable=gate and v3b >= 50,
                         Q2=gate and v3b >= 50 and second[0] >= 20 and second[1] > 0,
                         N1_B_minus_A=n1[0], N1_lo=n1[1], N1_hi=n1[2]))
    dec = pd.DataFrame(rows)
    dec.to_csv(f"{res}/decision.csv", index=False, float_format="%.1f")
    print(dec.round(1).T.to_string())
    for q, base in (("Q1", "gate"), ("Q2", "Q2_interpretable")):
        total, yes = int(dec[base].sum()), int(dec[q].sum())
        verdict = "uninterpretable" if total < 2 else ("yes" if yes >= 2 and yes > total / 2 else "no")
        print(f"{q}: {yes} of {total} models -> {verdict}")

    # replication of condition A against Gray's released item scores (bfloat16 log-softmax, ties wrong)
    gray = pd.read_csv(gray_csv)
    rep = []
    for m in MODELS:
        g = gray[gray.model == GRAY[m]][["family_id", "checkpoint", "correct_crit"]]
        j = data[m, "A"].merge(g, on=["family_id", "checkpoint"], validate="1:1")
        assert len(j) == 6000, (m, len(j))
        j["mine"] = (j.delta16 > 0).astype(int)
        cell = j.groupby(["checkpoint", "nums"])[["mine", "correct_crit"]].mean() * 100
        d = (cell.mine - cell.correct_crit).abs()
        rep.append((m, d.max(), int((d > 2).sum()), 100 * (j.mine == j.correct_crit).mean()))
    rep = pd.DataFrame(rep, columns=["model", "max_cell_diff", "cells_over_2", "item_agreement"])
    rep.to_csv(f"{res}/replication.csv", index=False, float_format="%.2f")
    print(rep.to_string(index=False))

    # descriptive: missing middle verb at the V2 position
    mv = []
    for m in MODELS:
        for c in "ABD":
            x = data[m, c][data[m, c].checkpoint == "V2"]
            aux = np.exp(x.lp_is) + np.exp(x.lp_are)
            verb = np.exp(x.lp_v2_good) + np.exp(x.lp_v2_bad)
            mv.append((m, c, (aux / (aux + verb)).mean()))
    mv = pd.DataFrame(mv, columns=["model", "condition", "share_is_are"])
    mv.to_csv(f"{res}/missing_verb.csv", index=False, float_format="%.3f")
    print(mv.pivot(index="model", columns="condition", values="share_is_are").round(2))


if __name__ == "__main__":
    main()
