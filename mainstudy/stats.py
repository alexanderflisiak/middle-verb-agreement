"""Controller effects, paired contrasts and intervals that respect crossed words.

A controller effect is the share of plural choices with a plural controller minus that share with
a singular controller, number patterns weighted equally, ties excluded, in percentage points.
A contrast is a weighted sum of controller effects of several cells over the same families.

Interval: variance from family-level influence values u_i, adding the cross products of families
that share a noun (in any position) or a verb (as V2 or V3) (multiway cluster-robust variance;
Cameron, Gelbach and Miller 2011; multi-membership as in Aronow, Samii and Assenova 2015).
"""
import numpy as np
from scipy.stats import t as student


def effect_and_influence(y, controller_plural, pattern):
    """y: 1 plural choice, 0 singular, nan tie. Returns effect (points) and influence per family."""
    u = np.zeros(len(y))
    total = 0.0
    keep = ~np.isnan(y)
    for is_plural, sign in ((True, 1.0), (False, -1.0)):
        pats = np.unique(pattern[controller_plural == is_plural])
        for p in pats:
            m = (pattern == p) & keep
            share = y[m].mean()
            total += sign * share / len(pats)
            u[m] = sign * (y[m] - share) / (len(pats) * m.sum())
    return 100 * total, 100 * u


def variance(u, nouns, verbs):
    """u: (families,), nouns: (families, k) ids, verbs: (families, m) ids, one column per role."""
    own = float(np.sum(u ** 2))
    parts = {"family": own}
    s = np.zeros(int(nouns.max()) + 1)
    for j in range(nouns.shape[1]):
        np.add.at(s, nouns[:, j], u)
    parts["noun"] = float(np.sum(s ** 2)) - nouns.shape[1] * own
    # V2 and V3 come from the same verb list, so both roles are one clustering dimension
    s = np.zeros(int(verbs.max()) + 1)
    for j in range(verbs.shape[1]):
        np.add.at(s, verbs[:, j], u)
    parts["verb"] = float(np.sum(s ** 2)) - verbs.shape[1] * own
    return max(sum(parts.values()), own), parts


def interval(estimate, var, df, level):
    half = student.ppf(0.5 + level / 2, df) * np.sqrt(var)
    return estimate - half, estimate + half
