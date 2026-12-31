"""Download one pinned model into models_cache/<name>/ with curl. Usage: fetch.py NAME"""
import json
import os
import subprocess
import sys

from models import MODELS

KEEP = ("config.json", "generation_config.json", "tokenizer_config.json", "tokenizer.json",
        "tokenizer.model", "vocab.json", "merges.txt", "special_tokens_map.json", "added_tokens.json")


def curl(url, out=None):
    cmd = ["curl", "-sSfL", "--retry", "8", "--retry-delay", "20", "--retry-all-errors", url]
    if out:
        subprocess.run(cmd + ["-o", out + ".tmp"], check=True)
        os.replace(out + ".tmp", out)
        return None
    return subprocess.run(cmd, check=True, capture_output=True).stdout


def fetch(name, weights=True):
    repo, rev = MODELS[name]
    folder = f"models_cache/{name}"
    os.makedirs(folder, exist_ok=True)
    listing = json.loads(curl(f"https://huggingface.co/api/models/{repo}/revision/{rev}"))
    files = [s["rfilename"] for s in listing["siblings"]]
    wanted = [f for f in files if f in KEEP]
    if weights:
        st = [f for f in files if f.endswith(".safetensors") or f.endswith(".safetensors.index.json")]
        wanted += st or [f for f in files if f == "pytorch_model.bin"]
    for f in wanted:
        if not os.path.exists(f"{folder}/{f}"):
            curl(f"https://huggingface.co/{repo}/resolve/{rev}/{f}", f"{folder}/{f}")
    return folder


if __name__ == "__main__":
    print(fetch(sys.argv[1]))
