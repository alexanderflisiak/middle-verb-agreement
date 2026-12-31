"""Write made-up raw scores for every model, to test analyze.py and mixed.R. No model is used.

Built-in truth (controller effect, points): "that" +30, depth 2 -10, adverbial -10.
Usage: simulate_raw.py OUT_DIR
"""
import os
import sys

import numpy as np
import pandas as pd

from models import MODELS

sent = pd.read_csv("data/sentences.csv.gz")
os.makedirs(sys.argv[1], exist_ok=True)
rng = np.random.default_rng(1)
for model in MODELS:
    part = sent.cell.str.split("_")
    base = np.full(len(sent), 60.0)
    v2 = (sent.position == "V2").to_numpy()
    struct, that = part.str[1], part.str[2]
    base += 30 * ((that == "1") & v2) - 15 * ((that == "0") & v2)
    base -= 10 * (struct.isin(["orc", "outer", "inner", "src"]) & v2).to_numpy()
    base -= 10 * ((part.str[3] == "l") & v2).to_numpy()
    base[~v2] = 85.0
    pos = sent.position.map({"V2": 1, "V3": 2, "COP": 0}).to_numpy()
    plural = np.array([p[i] == "P" for p, i in zip(sent.pattern, pos)])
    correct = rng.random(len(sent)) < 0.5 + base / 200
    diff = np.where(correct == plural, 1.0, -1.0) * rng.gamma(2, 1, len(sent))  # lp_pl - lp_sg
    pd.DataFrame(dict(family=sent.family, cell=sent.cell, lp_sg=-5 - diff / 2, lp_pl=-5 + diff / 2)
                 ).to_csv(f"{sys.argv[1]}/{model}.csv.gz", index=False)
