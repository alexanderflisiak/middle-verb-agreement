"""Download one pinned model into models_cache/<name>/ with curl. Usage: fetch.py NAME"""
import os
import subprocess
import sys

from models import MODELS

FILES = {
    "olmicro": ["config.json", "configuration_olmicro.py", "modeling_olmicro.py", "tokenizer.json",
                "tokenizer_config.json", "model.safetensors"],
    "qwen3.5": ["config.json", "tokenizer.json", "tokenizer_config.json", "merges.txt", "vocab.json",
                "model.safetensors.index.json", "model.safetensors-00001-of-00001.safetensors"],
    "gemma4": ["config.json", "generation_config.json", "tokenizer.json", "tokenizer_config.json",
               "model.safetensors"],
}


def fetch(name):
    repo, rev = MODELS[name]
    folder = f"models_cache/{name}"
    os.makedirs(folder, exist_ok=True)
    for f in FILES[name]:
        if not os.path.exists(f"{folder}/{f}"):
            subprocess.run(["curl", "-sSfL", "--retry", "20", "--retry-delay", "30", "--retry-all-errors",
                            f"https://huggingface.co/{repo}/resolve/{rev}/{f}", "-o", f"{folder}/{f}.tmp"],
                           check=True)
            os.replace(f"{folder}/{f}.tmp", f"{folder}/{f}")
    return folder


if __name__ == "__main__":
    print(fetch(sys.argv[1]))
