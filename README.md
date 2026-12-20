# Stillfinder

**Search your own photos in plain English, offline.** Type *sunset on the beach* or *a player in a football uniform* and browse the 12 closest matches. Expand **Show full path** under a thumbnail to find the original.

Python · Sentence Transformers · CLIP ViT-B/32 · SQLite · Streamlit

## Quick start

Tested environment: Python 3.12.4 on Apple silicon. Use a terminal on macOS with Python 3.12, Git and curl installed. For a fresh copy run

```bash
git clone https://github.com/dev2solid/photo-search.git
cd photo-search
python3 --version
python3 -m venv .venv
source .venv/bin/activate
python -m pip install -r requirements.txt
python download.py
```

The first setup downloads Python packages and about 600 MB of [CLIP model files](https://huggingface.co/sentence-transformers/clip-ViT-B-32). No account, API key or subscription is required.

Copy images into **photos/** beside **photos/README.md**. Nested folders work too. Then run

```bash
python library.py
python -m streamlit run app.py
```

Open [127.0.0.1:8501](http://127.0.0.1:8501). Type a description and press Enter. After changing your library, click **Re-index** or run `python library.py` again. Use Ctrl+C to stop the server. Next time, from the project folder, run

```bash
source .venv/bin/activate
python -m streamlit run app.py
```

## How search works

An embedding is a list of numbers representing what a picture or phrase means to the model. CLIP learned from pictures paired with captions. It puts both kinds of input into the same 512-dimensional space. A picture of waves at dusk can land close to the phrase “sunset on the beach” even if the file is named IMG_0342.JPG.

Stillfinder scales each list to unit length. Multiplying corresponding numbers and adding them gives cosine similarity. Higher scores mean closer matches. A score of 0.30 does **not** mean 30% confidence. Even unrelated searches return the closest available pictures. CLIP can recognize a football uniform but has no way to know which person is you.

The index stores relative paths, file sizes, timestamps and embeddings. A repeat scan compares metadata and only runs CLIP on new or changed paths. Moving a file counts as a new path. Deleted and unreadable images drop out of the results. Each search embeds just the text and compares it with all stored vectors in memory.

## Project map

| File | Job |
| --- | --- |
| requirements.txt | Lists the Python packages to install in the isolated .venv folder. |
| download.py | Fetches a fixed version of CLIP into .model/ once. |
| library.py | Scans folders, builds library.sqlite and ranks photos. |
| app.py | Runs the search screen and Re-index button. |
| photos/README.md | Marks where to put JPG, JPEG, PNG and WebP files. |
| .streamlit/config.toml | Binds the server to this computer, disables usage reporting and sets colors. |
| .gitignore | Keeps photos, the index, weights and virtual environment out of normal Git commits. |
| test_search.py | Creates temporary drawings and tests the UI, ranking, cache and result limit. |

## Privacy

GitHub hosts the code. Search runs on your CPU and the browser receives thumbnails over the loopback connection. The model loads from disk in offline mode. Keep the project outside cloud-synced folders if you use iCloud Drive or another backup service. Treat the SQLite file as private. Avoid force-adding ignored files to Git.

## Troubleshooting

- **Module not found** — From the repository folder run `source .venv/bin/activate` and repeat the pip install command.
- **No compatible wheel** — Check `python --version` and recreate the environment with `python3.12 -m venv .venv` in a fresh checkout.
- **Missing model or interrupted setup** — Reconnect and rerun `python download.py`. For damaged weights, move .model aside first.
- **No results** — Check the folder displayed in the app and click Re-index. Convert HEIC files to JPEG. Check skipped files for damage or permission errors.
- **Slow first scan** — The CPU reads every new image. Later scans reuse saved vectors.
- **Damaged index** — Stop Streamlit, move library.sqlite aside and rerun `python library.py`.
- **Port busy** — Run `python -m streamlit run app.py --server.port 8502` and open http://127.0.0.1:8502.

## Reproduce the search test

Run `python test_search.py` after setup. It creates four simple drawings in a temporary folder with numeric filenames. It exercises Streamlit's Re-index and search controls and checks the top result path. All four queries ranked the intended drawing first in a local CPU run.

| Query | First result | Similarity | Runner-up |
|---|---|---:|---:|
| sunset on the beach | 03.png · beach sunset | 0.284 | 0.167 |
| a green pine tree | 04.webp · pine tree | 0.301 | 0.247 |
| blue square | 02.jpeg · blue square | 0.314 | 0.248 |
| red circle | 01.JPG · red circle | 0.298 | 0.231 |

The test also checks unchanged, changed, added, removed and unreadable files and the 12-result cap. These are smoke tests on drawings. Real library accuracy will vary.
