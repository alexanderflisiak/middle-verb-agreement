"""Fail unless every scored form is one token after a space in all eight tokenizers."""
from transformers import AutoTokenizer

from fetch import fetch
from lexicon import VERBS, third_person
from models import MODELS

words = ["is", "are"] + [w for v in VERBS for w in (v, third_person(v))]
bad = []
for name in MODELS:
    tok = AutoTokenizer.from_pretrained(fetch(name, weights=False))
    bad += [(name, w) for w in words if len(tok(" " + w, add_special_tokens=False)["input_ids"]) != 1]
    print(name, "checked", len(words), "forms", flush=True)
assert not bad, bad
print("all single tokens")
