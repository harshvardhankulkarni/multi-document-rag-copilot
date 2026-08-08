"""Download a large public-domain document corpus for P2 from Project Gutenberg.

Gives the RAG copilot a big, varied, real-world corpus to chunk and answer
questions against. Public domain, safe to commit.

Run (from repo root):  python scripts/download_corpus.py
Out:  data/corpus/gutenberg-<name>.txt  (one per book)
"""
import os
import urllib.request

# gutenberg id -> short name
BOOKS = {
    1342: "pride-and-prejudice",
    11: "alice-wonderland",
    174: "dorian-gray",
    1661: "sherlock-adventures",
    2701: "moby-dick",
    84: "frankenstein",
    98: "tale-of-two-cities",
    25344: "heart-of-darkness",
    43: "dr-jekyll-and-mr-hyde",
    768: "wuthering-heights",
    1400: "great-expectations",
    1080: "tess-of-durberville",
    2591: "grimms-fairy-tales",
    236: "meditations",
    1232: "the-prince",
    345: "dracula",
}

OUT_DIR = "data/corpus"
os.makedirs(OUT_DIR, exist_ok=True)

count = 0
for gid, name in BOOKS.items():
    url = f"https://www.gutenberg.org/files/{gid}/{gid}-0.txt"
    out = os.path.join(OUT_DIR, f"gutenberg-{name}.txt")
    try:
        print(f"fetching {gid} ({name})")
        with urllib.request.urlopen(url, timeout=60) as r:
            data = r.read()
        with open(out, "wb") as f:
            f.write(data)
        count += 1
    except Exception as e:
        print(f"  skip {name}: {e}")

print(f"Downloaded {count} documents into {OUT_DIR}/")