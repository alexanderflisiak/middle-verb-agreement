"""Score the main study's sentences with one newer model. float32, CPU, batch size 8, resumable.
The scoring function is the main study's (../mainstudy/run.py), unchanged.
Usage: run.py NAME OUT_DIR [--no-bos]
"""
import os
import sys
import time

import pandas as pd
import torch

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
from fetch import fetch  # noqa: E402  (this folder's, before the main study's is on the path)
from load import Tokenizer, load  # noqa: E402

sys.path.append(os.path.join(HERE, "..", "mainstudy"))
import importlib.util  # noqa: E402

spec = importlib.util.spec_from_file_location("mainstudy_run", os.path.join(HERE, "..", "mainstudy", "run.py"))
main_run = importlib.util.module_from_spec(spec)
spec.loader.exec_module(main_run)

SHARD = 100  # families per saved shard


def main():
    name, out, bos = sys.argv[1], sys.argv[2], "--no-bos" not in sys.argv
    final = f"{out}/{name}.csv.gz"
    if os.path.exists(final):
        return
    os.makedirs(out, exist_ok=True)
    data = pd.read_csv(os.path.join(HERE, "..", "mainstudy", "data", "sentences.csv.gz"))
    torch.set_num_threads(4)
    folder = fetch(name)
    tok = Tokenizer(folder, bos)
    model, _ = load(name, folder)
    parts, t = [], time.time()
    for a in range(0, data.family.max() + 1, SHARD):
        part = f"{out}/part_{name}_{a}.csv"
        if not os.path.exists(part):
            rows = data[(data.family >= a) & (data.family < a + SHARD)]
            main_run.score(model, tok, rows).to_csv(part + ".tmp", index=False)
            os.replace(part + ".tmp", part)
            print(name, a, f"{time.time() - t:.0f}s", flush=True)
        parts.append(pd.read_csv(part))
    pd.concat(parts, ignore_index=True).to_csv(final + ".tmp", index=False, compression="gzip")
    os.replace(final + ".tmp", final)
    print(name, "done", f"{time.time() - t:.0f}s", flush=True)


if __name__ == "__main__":
    main()
