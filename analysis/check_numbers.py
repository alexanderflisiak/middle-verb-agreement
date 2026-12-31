"""Recompute the ranges stated in the text from the result files. Usage (in analysis/): python3 check_numbers.py"""
import pandas as pd

c = pd.read_csv("../mainstudy/results/cells.csv").pivot(index="model", columns="cell", values="effect")
k = pd.read_csv("../mainstudy/results/contrasts.csv").pivot(index="model", columns="contrast", values="estimate")
six = c.drop(["olmo1b", "qwen3b"])
k6 = k.drop(["olmo1b", "qwen3b"])


def rng(name, s):
    print(f"{name:45s} {s.min():7.1f} {s.max():7.1f}")


for col in ("P", "D", "A", "PxD", "ORC_minus_SRC"):
    rng(col, k6[col])
rng("no third noun, adv", six.V2_none_1_l)
rng("phrase, adv", six.V2_pp_1_l)
rng("object relative, adv", six.V2_orc_1_l)
rng("third-noun loss, adv", six.V2_none_1_l - six.V2_pp_1_l)
rng("adverbial loss without N3", six.V2_none_1_s - six.V2_none_1_l)
rng("phrase loss, no adv", six.V2_none_1_s - six.V2_pp_1_s)
rng("adverbial loss, bare, no N3", six.V2_none_0_s - six.V2_none_0_l)
rng("object relative, bare, adv", six.V2_orc_0_l)
rng("outer that only", six.V2_outer_1_l)
rng("inner that only", six.V2_inner_1_l)
print("third-noun loss larger than D:", ((six.V2_none_1_l - six.V2_pp_1_l) > -k6.D).sum(), "of 6")
