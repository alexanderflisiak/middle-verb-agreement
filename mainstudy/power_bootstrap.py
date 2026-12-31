"""Compare the crossed (product-weight) bootstrap of the plan draft with stats.variance."""
import numpy as np
import pandas as pd

exec(open("power.py").read().split("rows = []")[0])  # same data generator
from stats import effect_and_influence, variance

rng = np.random.default_rng(1)
boot_se, robust_se, est = [], [], []
for _ in range(200):
    (b, a), nouns, verbs = draw(0, 1.0)
    values = []
    for _b in range(300):
        w = np.bincount(rng.integers(0, N, N), minlength=N).astype(float)
        cn = np.bincount(rng.integers(0, NOUNS, NOUNS), minlength=NOUNS)
        for j in range(3):
            w *= cn[nouns[:, j]]
        for j in range(2):
            w *= np.bincount(rng.integers(0, VERBS, VERBS), minlength=VERBS)[verbs[:, j]]
        d = 0.0
        for y, s in ((a, 1), (b, -1)):
            for pl, sign in ((True, 1), (False, -1)):
                pats = np.unique(pattern[plural == pl])
                d += s * sign * 100 * np.mean([np.average(y[pattern == p], weights=w[pattern == p] + 1e-12) for p in pats])
        values.append(d)
    boot_se.append(np.std(values))
    ea, ua = effect_and_influence(a, plural, pattern)
    eb, ub = effect_and_influence(b, plural, pattern)
    est.append(ea - eb)
    robust_se.append(variance(ua - ub, nouns, verbs)[0] ** 0.5)
out = dict(true_sd=np.std(est), mean_se_robust=np.mean(robust_se), mean_se_product_bootstrap=np.mean(boot_se))
print(out)
pd.DataFrame([out]).round(2).to_csv("results/power_bootstrap.csv", index=False)
