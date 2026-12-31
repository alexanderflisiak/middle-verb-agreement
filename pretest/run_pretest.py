#!/usr/bin/env python3
"""Score the five pretest conditions (see PLAN.md). Resumable: one CSV per model and condition.

Scoring logic follows score_minpairs.py of github.com/dmgray2/agreement-interference (MIT),
commit 784599c. Usage: run_pretest.py CE_AGREE_DIR OUT_DIR [MODEL ...]
"""
import json
import os
import sys
import time

import pandas as pd
import torch
from transformers import AutoModelForCausalLM, AutoTokenizer

MODELS = {
    "gpt2": ("openai-community/gpt2", "607a30d783dfa663caf39e06633721c8d4cfcd7e"),
    "pythia410": ("EleutherAI/pythia-410m", "9879c9b5f8bea9051dcb0e68dff21493d67e9d4f"),
    "qwen1.5b": ("Qwen/Qwen2.5-1.5B", "8faed761d45a263340a0528343f099c05c9a4323"),
    "qwen3b": ("Qwen/Qwen2.5-3B", "3aab1f1954e9cc14eb9509a215f9e5ca08227a9b"),
}
STIM = "data/stimuli/minpairs.ce2fam.generated.v0.7_nf2000.jsonl"


def build(ce_dir):
    """Return {condition: [(family, checkpoint, nums, prefix, good, bad)]}."""
    nouns = pd.read_csv(f"{ce_dir}/data/lexicons/lexicon_nouns.csv").set_index("noun_id")
    verbs = pd.read_csv(f"{ce_dir}/data/lexicons/lexicon_verbs_transitive.csv").set_index("verb_id")
    rows = [json.loads(line) for line in open(f"{ce_dir}/{STIM}", encoding="utf-8")]
    items = {c: [] for c in "ABCDE"}
    for r in rows:
        m = r["meta"]
        fam, cp = m["family_id"], m["checkpoint"]
        num = {k: m["nums"][k] for k in ("NP1", "NP2", "NP3")}
        nums = "".join("P" if num[k] == "pl" else "S" for k in ("NP1", "NP2", "NP3"))
        n1, n2, n3 = (nouns.loc[m["lex"][k], num[k]] for k in ("NP1", "NP2", "NP3"))
        v2 = verbs.loc[m["lex"]["V2"]]
        v3 = verbs.loc[m["lex"]["V3"]]
        v2_ok = v2["pres_pl"] if num["NP2"] == "pl" else v2["pres_sg"]
        v3_ok = v3["pres_pl"] if num["NP3"] == "pl" else v3["pres_sg"]
        cop_ok = "are" if num["NP1"] == "pl" else "is"

        # A: the released item, unchanged. B: the same with "that".
        items["A"].append((fam, cp, nums, r["prefix"], r["good"], r["bad"]))
        head_a = f"The {n1} the {n2} the {n3}"
        head_b = f"The {n1} that the {n2} that the {n3}"
        assert r["prefix"].startswith(head_a), (r["prefix"], head_a)
        items["B"].append((fam, cp, nums, head_b + r["prefix"][len(head_a):], r["good"], r["bad"]))
        if cp == "V3":
            continue
        for cond, head in (("C", f"The {n1} the {n2}"), ("D", f"The {n1} that the {n2}"),
                           ("E", f"The {n1} that the {n2} near the {n3}")):
            prefix = head if cp == "V2" else f"{head} {v2_ok}"
            items[cond].append((fam, cp, nums, prefix, r["good"], r["bad"]))
        # Sanity: rebuilt A must equal the released prefix.
        if cp == "V2":
            assert r["prefix"] == f"{head_a} {v3_ok}" and r["good"].startswith(f" {v2_ok} "), r
        if cp == "COPULA":
            assert r["prefix"] == f"{head_a} {v3_ok} {v2_ok}" and r["good"].startswith(f" {cop_ok} "), r
    return items


def first_differing_span(g, b, start):
    i = start
    while i < len(g) and i < len(b) and g[i] == b[i]:
        i += 1
    if i >= len(g) or i >= len(b):
        return (i, min(len(g), len(b))) if i < max(len(g), len(b)) else (start, start)
    j = i
    while j < len(g) and j < len(b) and g[j] != b[j]:
        j += 1
    return (i, j)


def logprobs(model, ids_list, spans, pad):
    """Summed token log probabilities over each span: (float32, bfloat16 log-softmax)."""
    width = max(len(x) for x in ids_list)
    ids = torch.tensor([x + [pad] * (width - len(x)) for x in ids_list])
    mask = torch.tensor([[1] * len(x) + [0] * (width - len(x)) for x in ids_list])
    with torch.inference_mode():
        logits = model(input_ids=ids, attention_mask=mask).logits
        out = []
        for i, (s, e) in enumerate(spans):
            tot32 = tot16 = 0.0
            for j in range(s, e):
                row = logits[i, j - 1]
                tot32 += float(torch.log_softmax(row, -1, dtype=torch.float32)[ids[i, j]])
                tot16 += float(torch.log_softmax(row, -1)[ids[i, j]])
            out.append((tot32, tot16))
    return out


def score(model, tok, items, cond, batch=64):
    enc = lambda s: tok(s, add_special_tokens=False)["input_ids"]
    pad = tok.pad_token_id if tok.pad_token_id is not None else tok.eos_token_id
    rows = []
    for a in range(0, len(items), batch):
        chunk = items[a:a + batch]
        ids, spans = [], []
        for fam, cp, nums, prefix, good, bad in chunk:
            p = len(enc(prefix))
            g, b = enc(prefix + good), enc(prefix + bad)
            span = first_differing_span(g, b, p)
            ids += [g, b]
            spans += [span, span]
        lp = logprobs(model, ids, spans, pad)
        missing = {}
        if cond in "ABD":  # P(is), P(are), P(both V2 forms) at the V2 position
            ids2, spans2, owner = [], [], []
            for k, (fam, cp, nums, prefix, good, bad) in enumerate(chunk):
                if cp != "V2":
                    continue
                p = len(enc(prefix))
                for word in (" is", " are", " " + good.split()[0], " " + bad.split()[0]):
                    x = enc(prefix + word)
                    ids2.append(x)
                    spans2.append((p, len(x)))
                owner.append(k)
            if owner:
                lp2 = logprobs(model, ids2, spans2, pad)
                for n, k in enumerate(owner):
                    missing[k] = [v[0] for v in lp2[4 * n:4 * n + 4]]
        for k, (fam, cp, nums, prefix, good, bad) in enumerate(chunk):
            g32, g16 = lp[2 * k]
            b32, b16 = lp[2 * k + 1]
            m = missing.get(k, [None] * 4)
            rows.append((fam, cp, nums, prefix, g32 - b32, g16 - b16, *m))
    return pd.DataFrame(rows, columns=["family_id", "checkpoint", "nums", "prefix", "delta32", "delta16",
                                       "lp_is", "lp_are", "lp_v2_good", "lp_v2_bad"])


def main():
    ce_dir, out = sys.argv[1], sys.argv[2]
    wanted = sys.argv[3:] or list(MODELS)
    os.makedirs(out, exist_ok=True)
    items = build(ce_dir)
    torch.set_num_threads(4)
    for name in wanted:
        todo = [c for c in items if not os.path.exists(f"{out}/{name}_{c}.csv")]
        if not todo:
            continue
        repo, rev = MODELS[name]
        tok = AutoTokenizer.from_pretrained(repo, revision=rev)
        model = AutoModelForCausalLM.from_pretrained(repo, revision=rev, dtype=torch.bfloat16).eval()
        for cond in todo:
            t = time.time()
            parts = []
            for a in range(0, len(items[cond]), 1000):  # shards, so that a killed run can resume
                part = f"{out}/part_{name}_{cond}_{a}.csv"
                if not os.path.exists(part):
                    score(model, tok, items[cond][a:a + 1000], cond).to_csv(part + ".tmp", index=False)
                    os.replace(part + ".tmp", part)
                    print(name, cond, a, f"{time.time() - t:.0f}s", flush=True)
                parts.append(pd.read_csv(part))
            df = pd.concat(parts, ignore_index=True)
            df.to_csv(f"{out}/{name}_{cond}.csv.tmp", index=False)
            os.replace(f"{out}/{name}_{cond}.csv.tmp", f"{out}/{name}_{cond}.csv")
            print(name, cond, len(df), f"{time.time() - t:.0f}s", flush=True)


if __name__ == "__main__":
    main()
