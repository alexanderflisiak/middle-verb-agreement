"""Gemma 4 without <bos> (sensitivity, decides nothing): the main study's estimates and intervals,
no mixed model. Usage: sensitivity_nobos.py  ->  results/nobos/*.csv
"""
import importlib.util
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
MAIN = os.path.join(HERE, "..", "mainstudy")
sys.path.insert(0, MAIN)
spec = importlib.util.spec_from_file_location("mainstudy_analyze", os.path.join(MAIN, "analyze.py"))
a = importlib.util.module_from_spec(spec)
spec.loader.exec_module(a)
a.MODELS = {"gemma4": None}
out = os.path.join(HERE, "results", "nobos")
os.makedirs(out, exist_ok=True)
os.chdir(MAIN)
sys.argv = ["analyze.py", os.path.join(HERE, "results", "raw_nobos"), out]
a.main()
