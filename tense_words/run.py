"""Score every row of data/sentences.csv.gz. float32, CPU, batch 8, resumable in shards.
Usage: run.py OUT_DIR MODEL   (run in tense_words/; models in ../mainstudy/models_cache)

Per row and verb form: lp = log P(first token of the form) after the prefix, ntok = tokens of the
form, al = log P(all tokens of the form) + log P(the copula of N1 after it).
"""
import os
import sys
import time

import pandas as pd
import torch
from transformers import AutoModelForCausalLM, AutoTokenizer

sys.path.insert(0, "../mainstudy")
BATCH, SHARD = 8, 1000


def score(model, tok, rows):
    enc = lambda s: tok(s, add_special_tokens=False)["input_ids"]
    seqs = []  # (ids, first scored position, tokens of the verb form)
    for r in rows.itertuples():
        start = len(enc(r.prefix))
        for form in (r.sg, r.pl):
            ids = enc(f"{r.prefix} {form} {r.cop}")
            verb = enc(f"{r.prefix} {form}")
            assert ids[:len(verb)] == verb and verb[:start] == enc(r.prefix), (r.prefix, form)
            seqs.append((ids, start, len(verb) - start))
    out = [None] * len(seqs)
    order = sorted(range(len(seqs)), key=lambda i: len(seqs[i][0]))
    for a in range(0, len(order), BATCH):
        chunk = order[a:a + BATCH]
        width = max(len(seqs[i][0]) for i in chunk)
        ids = torch.tensor([seqs[i][0] + [0] * (width - len(seqs[i][0])) for i in chunk])
        mask = torch.tensor([[1] * len(seqs[i][0]) + [0] * (width - len(seqs[i][0])) for i in chunk])
        with torch.inference_mode():
            logits = model(input_ids=ids, attention_mask=mask).logits
        for j, i in enumerate(chunk):
            x, s, n = seqs[i]
            lp = torch.log_softmax(logits[j, s - 1:len(x) - 1], -1, dtype=torch.float32)
            lp = lp[torch.arange(len(x) - s), torch.tensor(x[s:])]
            out[i] = (float(lp[0]), n, float(lp.double().sum()))
    res = rows[["words", "family", "cell"]].reset_index(drop=True)
    for k, name in enumerate(("sg", "pl")):
        lp, n, al = zip(*out[k::2])
        res[f"lp_{name}"], res[f"ntok_{name}"], res[f"al_{name}"] = lp, n, al
    return res


def main():
    out, name = sys.argv[1], sys.argv[2]
    os.makedirs(out, exist_ok=True)
    final = f"{out}/{name}.csv.gz"
    if os.path.exists(final):
        return
    data = pd.read_csv("data/sentences.csv.gz")
    torch.set_num_threads(4)
    folder = f"../mainstudy/models_cache/{name}"
    tok = AutoTokenizer.from_pretrained(folder)
    model = AutoModelForCausalLM.from_pretrained(folder, dtype=torch.float32).eval()
    parts, t = [], time.time()
    for a in range(0, len(data), SHARD):
        part = f"{out}/part_{name}_{a}.csv"
        if not os.path.exists(part):
            score(model, tok, data.iloc[a:a + SHARD]).to_csv(part + ".tmp", index=False)
            os.replace(part + ".tmp", part)
            print(name, a, f"{time.time() - t:.0f}s", flush=True)
        parts.append(pd.read_csv(part))
    pd.concat(parts, ignore_index=True).to_csv(final + ".tmp", index=False, compression="gzip")
    os.replace(final + ".tmp", final)
    print(name, "done", f"{time.time() - t:.0f}s", flush=True)


if __name__ == "__main__":
    main()
