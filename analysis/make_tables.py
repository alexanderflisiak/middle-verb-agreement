"""Write tables/*.tex from the committed result files. Usage (in analysis/): python3 make_tables.py"""
import sys

import numpy as np
import pandas as pd

sys.path.insert(0, "../mainstudy")
from stats import effect_and_influence  # noqa: E402

MODELS = {"gpt2": "GPT-2", "pythia410": "Pythia-410M", "olmo1b": "OLMo-2-1B",
          "qwen1.5b": "Qwen2.5-1.5B", "gpt2xl": "GPT-2 XL", "pythia2.8b": "Pythia-2.8B",
          "smollm3": "SmolLM3-3B", "qwen3b": "Qwen2.5-3B"}
FAIL = {"olmo1b", "qwen3b"}
M = "../mainstudy/results/"
T = "../tense_words/results/"


def name(m):
    return MODELS[m] + (r"$^\dagger$" if m in FAIL else "")


def num(x, d=0):
    s = f"{x:.{d}f}"
    if s.startswith("-"):
        return "$-$" + s[1:] if float(s) else s[1:]
    return s


def write(file, spec, header, rows):
    body = "\n".join(" & ".join(r) + r" \\" for r in rows)
    with open(f"tables/{file}.tex", "w") as f:
        f.write(f"\\begin{{tabular}}{{{spec}}}\n\\toprule\n{header} \\\\\n\\midrule\n{body}\n\\bottomrule\n\\end{{tabular}}\n")


cells = pd.read_csv(M + "cells.csv").set_index(["model", "cell"]).effect
con = pd.read_csv(M + "contrasts.csv").set_index(["model", "contrast"])
order = [m for m in MODELS if m not in FAIL] + [m for m in MODELS if m in FAIL]

write("v2", "lrrrr", "Model & no third noun & phrase & subject rel. & object rel.",
      [[name(m)] + [num(cells[m, c]) for c in ("V2_none_1_l", "V2_pp_1_l", "V2_src_1_l", "V2_orc_1_l")]
       for m in order])

write("contrasts", "lcccc", r"Model & P (\textit{that}) & D (second clause) & A (adverbial) & P$\times$D",
      [[name(m)] + [f"{num(con.loc[(m, c)].estimate)} [{num(con.loc[(m, c)].lo95)}, {num(con.loc[(m, c)].hi95)}]"
                    for c in ("P", "D", "A", "PxD")] for m in order])

gates = [("COP_pp_1_l", "copula, phrase"), ("COP_orc_1_l", "copula, object rel."),
         ("V2_none_1_l", "V2, no third noun"), ("V3_orc_1", "V3")]
write("gates", "lrrrr", "Model & " + " & ".join(g[1] for g in gates),
      [[name(m)] + [num(cells[m, c], 1) for c, _ in gates] for m in order])

labels = []
for struct, lab in (("none", "no third noun"), ("pp", "phrase"), ("orc", "object rel.")):
    for that in (1, 0):
        for length in ("s", "l"):
            labels.append((f"V2_{struct}_{that}_{length}",
                           f"V2, {lab}, {'that' if that else 'bare'}, {'adv.' if length == 'l' else 'no adv.'}"))
labels += [("V2_src_1_l", "V2, subject rel., that, adv."), ("V2_outer_1_l", "V2, outer that only, adv."),
           ("V2_inner_1_l", "V2, inner that only, adv."), ("V3_orc_1", "V3, that"), ("V3_orc_0", "V3, bare")]
for s, lab in (("pp", "phrase"), ("orc", "object rel.")):
    for that in (1, 0):
        labels.append((f"COP_{s}_{that}_l", f"copula, {lab}, {'that' if that else 'bare'}, adv."))
assert {c for c, _ in labels} == set(cells.loc["gpt2"].index) and len(labels) == 21
short = ["GPT-2", "Py-410M", "Qw-1.5B", "GPT2-XL", "Py-2.8B", "SmolLM", r"OLMo$^\dagger$", r"Qw-3B$^\dagger$"]
cols = ["gpt2", "pythia410", "qwen1.5b", "gpt2xl", "pythia2.8b", "smollm3", "olmo1b", "qwen3b"]
write("allcells", "l" + "r" * 8, "Cell & " + " & ".join(short),
      [[lab] + [num(cells[m, c]) for m in cols] for c, lab in labels])

prim = pd.read_csv(T + "primary.csv").set_index("model")
rows = []
for m in prim.index:
    p, o = prim.loc[m], con.loc[(m, "D")]
    rows.append([name(m), f"{num(-p.estimate, 1)} [{num(-p.hi95, 1)}, {num(-p.lo95, 1)}]", num(o.estimate, 1)])
write("tense", "lcc", "Model & V3 present [95\\% interval] & V3 past (main study)", rows)

q = pd.read_csv(T + "quantities.csv").set_index(["model", "scoring", "quantity"]).estimate
ms = ["gpt2", "pythia410", "qwen1.5b", "qwen3b"]
write("words", "llrrrrrr", "Model & scoring & Gray, pres. & Gray, past & main, pres. & main, past & tense part & word part",
      [[name(m), sc] + [num(-q[m, sc, k]) for k in ("D gray pres s", "D gray past s", "D main pres s", "D main past s")]
       + [num(q[m, sc, k]) for k in ("tense part", "word part")] for m in ms for sc in ("next", "aligned")])

# N3 split, long cells, main-study words, next-position scoring, from the raw scores
sent = pd.read_csv("../tense_words/data/sentences.csv.gz")
fam = sent[sent.words == "main"].drop_duplicates("family")[["family", "pattern"]].sort_values("family")


def split(raw, cell, mask):
    g = raw[(raw.words == "main") & (raw.cell == cell)].set_index("family").loc[fam.family[mask]]
    d = (g.lp_pl - g.lp_sg).to_numpy()
    pat = fam.pattern[mask]
    return effect_and_influence(np.where(d == 0, np.nan, (d > 0).astype(float)),
                                pat.str[1].eq("P").to_numpy(), pat.to_numpy())[0]


rows = []
same = (fam.pattern.str[1] == fam.pattern.str[2]).to_numpy()
for m in ms:
    raw = pd.read_csv(f"{T}raw/{m}.csv.gz")
    rows.append([name(m)] + [num(split(raw, f"B_{t}_l", part) - split(raw, "E_l", part))
                             for t in ("past", "pres") for part in (same, ~same)])
write("n3", "lrrrr", r"Model & past, N3$=$N2 & past, N3$\neq$N2 & present, N3$=$N2 & present, N3$\neq$N2", rows)


# ---------------------------------------------------------------------------------------------
# Added for round 3: analyses the two reviews asked for (all post hoc), from the raw scores,
# with the study's effect and variance functions. The printed lines are the numbers in the text.
from scipy.stats import t as student  # noqa: E402

from stats import variance  # noqa: E402

PASS = [m for m in MODELS if m not in FAIL]
full = pd.read_csv("../mainstudy/data/sentences.csv.gz")
f0 = full[full.cell == "V2_pp_0_s"].set_index("family").sort_index()
nid = {w: i for i, w in enumerate(sorted(set(f0.n1) | set(f0.n2) | set(f0.n3)))}
vid = {w: i for i, w in enumerate(sorted(set(f0.v2) | set(f0.v3)))}
NOUNS = np.stack([f0[c].map(nid).to_numpy() for c in ("n1", "n2", "n3")], 1)
VERBS = np.stack([f0[c].map(vid).to_numpy() for c in ("v2", "v3")], 1)
PAT = f0.pattern.to_numpy()
ADV = f0.adv.to_numpy()
Q = student.ppf(0.975, 61)
RAW = {}
for m in MODELS:
    d = pd.read_csv(f"{M}raw/{m}.csv.gz")
    d["lo"] = d.lp_pl - d.lp_sg
    d["pl"] = np.where(d.lo > 0, 1.0, np.where(d.lo < 0, 0.0, np.nan))
    RAW[m] = {k: d.pivot(index="family", columns="cell", values=k).sort_index() for k in ("pl", "lo")}


def eff(m, cell, noun=2, mask=None, key="pl"):
    """Effect of the number of noun 1, 2 or 3 on the choice (or log-probability difference)."""
    y = RAW[m][key][cell].to_numpy()
    mask = np.ones(len(y), bool) if mask is None else mask
    plural = np.array([p[noun - 1] == "P" for p in PAT])
    est, u_part = effect_and_influence(y[mask], plural[mask], PAT[mask])
    u = np.zeros(len(y))
    u[mask] = u_part
    if key == "lo":
        est, u = est / 100, u / 100
    return est, u


def ci(est, u, d=0):
    h = Q * np.sqrt(variance(u, NOUNS, VERBS)[0])
    return f"{num(est, d)} [{num(est - h, d)}, {num(est + h, d)}]"


def say(label, values):
    print(f"{label:52s}" + "  ".join(f"{v:7.2f}" for v in values))


# first and second noun by cell (table and figure)
cells_nf = [("V2_none_1_s", "no third noun", "no"), ("V2_none_1_l", "no third noun", "yes"),
            ("V2_pp_1_s", "phrase", "no"), ("V2_pp_1_l", "phrase", "yes"),
            ("V2_src_1_l", "subject rel.", "yes"),
            ("V2_orc_1_s", "object rel.", "no"), ("V2_orc_1_l", "object rel.", "yes")]
rec = []
for m in MODELS:
    for c, lab, adv in cells_nf:
        for noun in (1, 2, 3):
            e, u = eff(m, c, noun)
            h = Q * np.sqrt(variance(u, NOUNS, VERBS)[0])
            rec.append((m, c, noun, e, e - h, e + h))
nouns_df = pd.DataFrame(rec, columns=["model", "cell", "noun", "effect", "lo95", "hi95"])
nouns_df.to_csv("tables/nouns.csv", index=False, float_format="%.2f")
g = nouns_df.set_index(["model", "cell", "noun"]).effect
rows = [[name(m)] + [num(g[m, c, n]) for c in ("V2_pp_1_s", "V2_pp_1_l", "V2_orc_1_s", "V2_orc_1_l") for n in (1, 2)]
        for m in PASS + sorted(FAIL, key=list(MODELS).index)]
write("nouns", "l" + "r" * 8,
      r" & \multicolumn{2}{c}{phrase} & \multicolumn{2}{c}{phrase, adv.} & \multicolumn{2}{c}{object rel.} "
      r"& \multicolumn{2}{c}{object rel., adv.} \\" + "\nModel" + " & N1 & N2" * 4, rows)
for c, _, _ in cells_nf:
    for n in (1, 2, 3):
        s = [g[m, c, n] for m in PASS]
        say(f"N{n} effect {c} (min max)", [min(s), max(s)])

# accuracy (choice agrees with N2) per number pattern
PATTERNS = ["PPP", "PPS", "SSP", "SSS", "PSP", "PSS", "SPP", "SPS"]


def acc(m, cell, p):
    y = RAW[m]["pl"][cell].to_numpy()
    ok = (PAT == p) & ~np.isnan(y)
    return 100 * np.mean(y[ok] == (p[1] == "P"))


rows = []
for cell, lab in (("V2_pp_1_l", "phrase"), ("V2_orc_1_l", "object rel.")):
    for m in PASS:
        rows.append([lab if m == PASS[0] else "", name(m)] + [num(acc(m, cell, p)) for p in PATTERNS])
    for p in PATTERNS:
        say(f"accuracy {cell} {p} (min max)", [min(acc(m, cell, p) for m in PASS), max(acc(m, cell, p) for m in PASS)])
write("patterns", "ll" + "r" * 8, "Structure & Model & " + " & ".join(PATTERNS), rows)

# subject relative against phrase; cost of the object relative by the number of N1; shift to N1
same1 = np.array([p[0] == p[1] for p in PAT])
rows_src, rows_split = [], []
for m in PASS + sorted(FAIL, key=list(MODELS).index):
    a, ua = eff(m, "V2_src_1_l")
    b, ub = eff(m, "V2_pp_1_l")
    o, uo = eff(m, "V2_orc_1_l")
    rows_src.append([name(m), ci(a - b, ua - ub, 1), ci(o - a, uo - ua, 1)])
    say(f"SRC - phrase, ORC - SRC {m}", [a - b, o - a])
    vals = []
    for mask in (same1, ~same1):
        e1, u1 = eff(m, "V2_orc_1_l", mask=mask)
        e2, u2 = eff(m, "V2_pp_1_l", mask=mask)
        vals.append(ci(e1 - e2, u1 - u2))
    n1 = eff(m, "V2_orc_1_l", 1)[0] - eff(m, "V2_pp_1_l", 1)[0]
    total = (o - b) + n1
    rows_split.append([name(m), num(o - b), num(n1), num(total)] + vals)
    say(f"D: N2, N1, N1+N2, share of D in the sum {m}", [o - b, n1, total, total / (o - b)])
    say(f"  third noun: N2, N1, N1+N2 {m}",
        [b - eff(m, "V2_none_1_l")[0], eff(m, "V2_pp_1_l", 1)[0] - eff(m, "V2_none_1_l", 1)[0],
         b - eff(m, "V2_none_1_l")[0] + eff(m, "V2_pp_1_l", 1)[0] - eff(m, "V2_none_1_l", 1)[0]])
    say(f"  log-prob scale, D: N2, N1 {m}",
        [eff(m, "V2_orc_1_l", n, key="lo")[0] - eff(m, "V2_pp_1_l", n, key="lo")[0] for n in (2, 1)])
    per = np.array([eff(m, "V2_orc_1_l", mask=ADV == a_)[0] - eff(m, "V2_pp_1_l", mask=ADV == a_)[0]
                    for a_ in np.unique(ADV)])
    h = student.ppf(0.975, 3) * per.std(ddof=1) / 2
    say(f"  D by adverbial, then random-adverbial interval {m}", list(per) + [per.mean() - h, per.mean() + h])
write("src", "lcc", "Model & subject rel. $-$ phrase & object rel. $-$ subject rel.", rows_src)
write("split", "lrrrcc",
      r"Model & N2 & N1 & N1$+$N2 & N2, N1$=$N2 & N2, N1$\neq$N2", rows_split)

# the two steps on the log-probability scale (difference of lp_pl - lp_sg), with adverbial
rows = []
for m in PASS + sorted(FAIL, key=list(MODELS).index):
    vals = []
    for new, old in (("V2_pp_1_l", "V2_none_1_l"), ("V2_orc_1_l", "V2_pp_1_l")):
        for noun in (2, 1):
            a, ua = eff(m, new, noun, key="lo")
            b, ub = eff(m, old, noun, key="lo")
            vals.append(ci(a - b, ua - ub, 1))
            say(f"log scale {new} - {old} N{noun} {m}", [a - b])
    rows.append([name(m)] + vals)
write("logscale", "lcccc",
      r" & \multicolumn{2}{c}{third noun in a phrase} & \multicolumn{2}{c}{second object relative} \\"
      + "\nModel & N2 & N1 & N2 & N1", rows)

# verb plus copula scoring (aligned) for D with adverbial, on the follow-up's raw scores
for m in ms:
    raw = pd.read_csv(f"{T}raw/{m}.csv.gz")
    for t in ("past", "pres"):
        vals = []
        for cell in (f"B_{t}_l", "E_l"):
            g_ = raw[(raw.words == "main") & (raw.cell == cell)].set_index("family").loc[fam.family]
            d = (g_.al_pl - g_.al_sg).to_numpy()
            vals.append(effect_and_influence(np.where(d == 0, np.nan, (d > 0).astype(float)),
                                             fam.pattern.str[1].eq("P").to_numpy(), fam.pattern.to_numpy())[0])
        say(f"D aligned scoring {m} V3 {t}", [vals[0] - vals[1]])

# newer models (added run)
N = "../newer_models/results/"
nc = pd.read_csv(N + "cells.csv").set_index(["model", "cell"]).effect
nk = pd.read_csv(N + "contrasts.csv").set_index(["model", "contrast"])
ns = pd.read_csv(N + "secondary_new.csv").set_index(["model", "comparison"])
NEW = [("olmicro", "Olmicro 2.7B"), ("gemma4", "Gemma 4 E2B"), ("qwen3.5", r"Qwen3.5-2B$^\dagger$")]


def est(tab, key, d=0):
    r = tab.loc[key]
    return f"{num(r.estimate, d)} [{num(r.lo95, d)}, {num(r.hi95, d)}]"


write("newcells", "lrrrr", "Model & no third noun & phrase & subject rel. & object rel.",
      [[lab] + [num(nc[m, c]) for c in ("V2_none_1_l", "V2_pp_1_l", "V2_src_1_l", "V2_orc_1_l")] for m, lab in NEW])
write("newcontrasts", "lccc", "Quantity & " + " & ".join(lab for _, lab in NEW),
      [[label] + [est(nk, (m, c)) for m, _ in NEW]
       for c, label in (("P", r"P (\textit{that})"), ("D", "D (object rel. $-$ phrase)"),
                        ("A", "A (adverbial)"), ("PxD", r"P$\times$D"))]
      + [[label] + [est(ns, (m, c)) for m, _ in NEW]
         for c, label in (("third_noun", "third noun"), ("SRC_minus_phrase", "subject rel. $-$ phrase"),
                          ("N1_minus_N2_at_ORC", "N1 $-$ N2, object rel."))])
