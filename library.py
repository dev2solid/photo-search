"""Offline CLIP search with a local SQLite cache."""
import os
import sqlite3
from contextlib import closing
from functools import lru_cache
from pathlib import Path

import numpy as np
from PIL import Image, ImageOps

os.environ.update(HF_HUB_OFFLINE="1", HF_HUB_DISABLE_TELEMETRY="1")
ROOT = Path(__file__).resolve().parent
PHOTOS = ROOT / "photos"
DB = ROOT / "library.sqlite"
FORMATS = {".jpg", ".jpeg", ".png", ".webp"}


@lru_cache(maxsize=1)
def model():
    if not (ROOT / ".model/0_CLIPModel/model.safetensors").exists():
        raise RuntimeError("Run python download.py first.")
    from sentence_transformers import SentenceTransformer
    return SentenceTransformer(str(ROOT / ".model"), device="cpu", local_files_only=True)


def encode(item):
    return model().encode([item], normalize_embeddings=True,
                          show_progress_bar=False)[0].astype(np.float32)


def photo(path, size):
    with Image.open(path) as source:
        source.thumbnail((size, size))
        return ImageOps.exif_transpose(source).convert("RGB")


def connect():
    db = sqlite3.connect(DB, timeout=60)
    db.execute("CREATE TABLE IF NOT EXISTS photos (name TEXT PRIMARY KEY, stamp TEXT, vector BLOB)")
    return db


def index(progress=None):
    PHOTOS.mkdir(exist_ok=True)
    paths = sorted(p for p in PHOTOS.rglob("*") if p.suffix.lower() in FORMATS
                   and p.is_file() and not p.is_symlink())
    updated = reused = 0
    skipped = []
    with closing(connect()) as db, db:
        db.execute("BEGIN IMMEDIATE")
        old = dict(db.execute("SELECT name, stamp FROM photos"))
        for i, path in enumerate(paths):
            name = str(path.relative_to(PHOTOS))
            if progress:
                progress((i + 1) / len(paths))
            try:
                info = path.stat()
                stamp = f"{info.st_size}-{info.st_mtime_ns}-{info.st_ctime_ns}"
                if old.get(name) == stamp:
                    del old[name]
                    reused += 1
                    continue
                image = photo(path, 1024)
            except (OSError, ValueError, Image.DecompressionBombError, SyntaxError):
                skipped.append(name)
                continue
            vector = encode(image)
            db.execute("INSERT OR REPLACE INTO photos VALUES (?, ?, ?)",
                       (name, stamp, vector.tobytes()))
            old.pop(name, None)
            updated += 1
        db.executemany("DELETE FROM photos WHERE name=?", [(n,) for n in old])
    return dict(encoded=updated, reused=reused, removed=len(old), skipped=skipped)


def count():
    with closing(connect()) as db:
        return db.execute("SELECT count(*) FROM photos").fetchone()[0]


def search(query):
    with closing(connect()) as db:
        rows = db.execute("SELECT name, vector FROM photos ORDER BY name").fetchall()
    if not rows or not query.strip():
        return []
    vectors = np.stack([np.frombuffer(blob, np.float32) for _, blob in rows])
    scores = vectors @ encode(query.strip())
    return [(PHOTOS / rows[i][0], float(scores[i]))
            for i in np.argsort(-scores, kind="stable")[:12]]


if __name__ == "__main__":
    print(index())
