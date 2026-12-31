"""Score every prompt of data/sentences.csv.gz: log probability of both verb forms at the next
position. float32, CPU, batch size 8. Resumable in shards. Usage: run.py OUT_DIR [MODEL ...]

One row per prompt: model, family, cell, lp_sg, lp_pl.
"""
import gc
import os
import sys
import time

import pandas as pd
import torch
from transformers import AutoModelForCausalLM, AutoTokenizer

from fetch import fetch
from models import MODELS

BATCH, SHARD = 8, 100  # prompts per pass; families per shard


def choice_id(tok, word):
    ids = tok(" " + word, add_special_tokens=False)["input_ids"]
    assert len(ids) == 1, (word, ids)
    return ids[0]


def score(model, tok, rows):
    """A causal model gives the next-word distribution at every position, so a prompt whose tokens
    start a longer prompt of the same family is read off that longer pass, not run again."""
    rows = rows.reset_index(drop=True)
    enc = [tok(p, add_special_tokens=False)["input_ids"] for p in rows.prefix]
    passes = []  # (token ids, [rows read from this pass])
    for _family, g in rows.groupby("family", sort=False):
        own = []
        for i in sorted(g.index, key=lambda i: -len(enc[i])):
            host = next((h for h in own if h[0][:len(enc[i])] == enc[i]), None)
            if host is None:
                own.append((enc[i], [i]))
            else:
                host[1].append(i)
        passes += own
    passes.sort(key=lambda h: len(h[0]))
    out = [None] * len(enc)
    for a in range(0, len(passes), BATCH):
        chunk = passes[a:a + BATCH]
        width = max(len(h[0]) for h in chunk)
        # right padding: a causal model cannot see it from earlier positions
        ids = torch.tensor([h[0] + [0] * (width - len(h[0])) for h in chunk])
        mask = torch.tensor([[1] * len(h[0]) + [0] * (width - len(h[0])) for h in chunk])
        with torch.inference_mode():
            logits = model(input_ids=ids, attention_mask=mask).logits
        for j, (_, members) in enumerate(chunk):
            for i in members:
                lp = torch.log_softmax(logits[j, len(enc[i]) - 1], -1, dtype=torch.float32)
                r = rows.iloc[i]
                out[i] = (int(r.family), r.cell, float(lp[choice_id(tok, r.sg)]),
                          float(lp[choice_id(tok, r.pl)]))
    return pd.DataFrame(out, columns=["family", "cell", "lp_sg", "lp_pl"])


def main():
    out, wanted = sys.argv[1], sys.argv[2:] or list(MODELS)
    os.makedirs(out, exist_ok=True)
    data = pd.read_csv("data/sentences.csv.gz")
    torch.set_num_threads(4)
    for name in wanted:
        final = f"{out}/{name}.csv.gz"
        if os.path.exists(final):
            continue
        folder = fetch(name)
        tok = AutoTokenizer.from_pretrained(folder)
        model = AutoModelForCausalLM.from_pretrained(folder, dtype=torch.float32).eval()
        parts, t = [], time.time()
        for a in range(0, data.family.max() + 1, SHARD):
            part = f"{out}/part_{name}_{a}.csv"
            if not os.path.exists(part):
                score(model, tok, data[(data.family >= a) & (data.family < a + SHARD)]).to_csv(part + ".tmp", index=False)
                os.replace(part + ".tmp", part)
                print(name, a, f"{time.time() - t:.0f}s", flush=True)
            parts.append(pd.read_csv(part))
        pd.concat(parts, ignore_index=True).to_csv(final + ".tmp", index=False, compression="gzip")
        os.replace(final + ".tmp", final)
        print(name, "done", f"{time.time() - t:.0f}s", flush=True)
        del model, tok  # two 3B models in float32 do not fit into memory together
        gc.collect()


if __name__ == "__main__":
    main()
