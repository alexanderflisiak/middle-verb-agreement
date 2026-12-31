"""Precision simulation before the main run: coverage and decision rates of one paired contrast.

Binary choices of two cells (b = reference, a = b + true effect) with word-specific effects on the
contrast. Word standard deviations (percentage points of controller effect) are set at or above the
largest values implied by results/pretest_components.csv. Seed 1.
"""
import numpy as np
import pandas as pd
from scipy.stats import norm

from stats import effect_and_influence, interval, variance

N, NOUNS, VERBS = 2000, 200, 62
SD = {"noun": 10.0, "v2": 15.0, "v3": 8.0}
SCENARIOS = {"plan": 1.0, "double word sd": 2.0}
rng = np.random.default_rng(1)

PATTERNS = np.array([a + b + c for a in "SP" for b in "SP" for c in "SP"])
pattern = np.repeat(PATTERNS, N // 8)
plural = np.array([p[1] == "P" for p in pattern])


def draw(true, scale):
    nouns = np.array([rng.choice(NOUNS, 3, replace=False) for _ in range(N)])
    v2 = rng.integers(0, VERBS, N)
    v3 = (v2 + rng.integers(1, VERBS, N)) % VERBS
    word = sum(rng.normal(0, SD["noun"] * scale, NOUNS)[nouns[:, j]] for j in range(3))
    # a verb may act alike as V2 and V3: its two effects are correlated (0.8)
    ev = rng.multivariate_normal([0, 0], [[1, .8], [.8, 1]], VERBS)
    word += SD["v2"] * scale * ev[v2, 0] + SD["v3"] * scale * ev[v3, 1]
    z = rng.multivariate_normal([0, 0], [[1, .5], [.5, 1]], N)
    out = []
    for k, (base, sign) in enumerate(((35, -0.5), (35 + true, 0.5))):
        effect = np.clip(base + sign * word, -100, 100) / 100
        correct = norm.cdf(z[:, k]) < 0.5 + effect / 2
        out.append(np.where(correct, plural, ~plural).astype(float))
    return out, nouns, np.column_stack([v2, v3])


rows = []
for name, scale in SCENARIOS.items():
    for true in (0, 10, 15, 30):
        est, se, rec = [], [], []
        for _ in range(2000):
            (b, a), nouns, verbs = draw(true, scale)
            ea, ua = effect_and_influence(a, plural, pattern)
            eb, ub = effect_and_influence(b, plural, pattern)
            d = ea - eb
            v, _parts = variance(ua - ub, nouns, verbs)
            lo95, hi95 = interval(d, v, VERBS - 1, 0.95)
            lo90, hi90 = interval(d, v, VERBS - 1, 0.90)
            effect = abs(d) >= 10 and (lo95 > 0 or hi95 < 0)
            none = not effect and -15 < lo90 and hi90 < 15
            est.append(d)
            se.append(v ** 0.5)
            rec.append((effect, none, not (effect or none), lo95, hi95))
        est, rec = np.array(est), np.array(rec, dtype=float)
        # clipping can move the realised effect slightly; coverage refers to the mean estimate
        centre = est.mean()
        rows.append(dict(scenario=name, true=true, mean_estimate=round(centre, 1),
                         sd_estimate=round(est.std(), 2), mean_se=round(float(np.mean(se)), 2),
                         coverage95=round(float(np.mean((rec[:, 3] <= centre) & (centre <= rec[:, 4]))), 3),
                         p_effect=round(rec[:, 0].mean(), 3), p_no_effect15=round(rec[:, 1].mean(), 3),
                         p_open=round(rec[:, 2].mean(), 3)))
        print(rows[-1], flush=True)
pd.DataFrame(rows).to_csv("results/power.csv", index=False)
