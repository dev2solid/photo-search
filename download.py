"""One-time model setup. This script never opens your photos."""
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path
import subprocess

ROOT = Path(__file__).resolve().parent / ".model"
REV = "327ab6726d33c0e22f920c83f2ff9e4bd38ca37f"
BASE = f"https://huggingface.co/sentence-transformers/clip-ViT-B-32/resolve/{REV}/"
FILES = ["modules.json", "config_sentence_transformers.json"] + [
    "0_CLIPModel/" + name for name in (
        "model.safetensors", "config.json", "merges.txt", "preprocessor_config.json",
        "special_tokens_map.json", "tokenizer_config.json", "vocab.json"
    )
]


def fetch(name):
    target = ROOT / name
    if target.exists():
        return
    target.parent.mkdir(parents=True, exist_ok=True)
    temp = target.with_suffix(".part")
    subprocess.run(["curl", "-fsSL", "--retry", "3", "-o", str(temp), BASE + name], check=True)
    temp.replace(target)
    print("Saved", name, flush=True)


if __name__ == "__main__":
    with ThreadPoolExecutor(4) as pool:
        list(pool.map(fetch, FILES))
