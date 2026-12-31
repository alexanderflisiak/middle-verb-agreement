"""Does the newer software change old scores? Rescore the first 100 families with GPT-2 (main
study revision) in this environment and compare with ../mainstudy/results/raw/gpt2.csv.gz.
Usage: check_stack.py GPT2_FOLDER
"""
import importlib.util
import os
import sys

import pandas as pd
import torch
from transformers import AutoModelForCausalLM, AutoTokenizer

HERE = os.path.dirname(os.path.abspath(__file__))
MAIN = os.path.join(HERE, "..", "mainstudy")
sys.path.append(MAIN)
spec = importlib.util.spec_from_file_location("mainstudy_run", os.path.join(MAIN, "run.py"))
main_run = importlib.util.module_from_spec(spec)
spec.loader.exec_module(main_run)

torch.set_num_threads(4)
data = pd.read_csv(os.path.join(MAIN, "data", "sentences.csv.gz"))
tok = AutoTokenizer.from_pretrained(sys.argv[1])
model = AutoModelForCausalLM.from_pretrained(sys.argv[1], dtype=torch.float32).eval()
new = main_run.score(model, tok, data[data.family < 100])
old = pd.read_csv(os.path.join(MAIN, "results", "raw", "gpt2.csv.gz"))
both = new.merge(old, on=["family", "cell"], suffixes=("_new", "_old"), validate="1:1")
assert len(both) == 2100
print("max |difference| in log probability:", max((both.lp_sg_new - both.lp_sg_old).abs().max(),
                                                  (both.lp_pl_new - both.lp_pl_old).abs().max()))
print("choices that changed:", int(((both.lp_pl_new > both.lp_sg_new) != (both.lp_pl_old > both.lp_sg_old)).sum()), "of", len(both))
