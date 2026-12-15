#!/usr/bin/env python3
"""Near-copy scan: does a generated scene lift phrases from the corpus?

  python3 harness/nearcopy.py scenes/myscene.txt [--n 10]

Builds the set of every n-word sequence of the corpus (and of Double Falshood
separately), then reports the longest matches found in the candidate text, with
the source they came from. A shared 10-word run in a 1613 English play is worth
looking at; a shared 20-word run is copying.

The corpus index is cached in results/ngram-index-<n>.json.gz.
"""
import argparse
import gzip
import json
import pathlib
import re

ROOT = pathlib.Path(__file__).resolve().parent.parent
CORPUS = ROOT / "corpus"
RESULTS = ROOT / "results"
WORD = re.compile(r"[a-z']+")


def toks(text):
    return WORD.findall(text.lower())


def sources():
    for p in sorted(CORPUS.rglob("*.txt")):
        if p.name == "cardenio.corpus.txt":
            continue
        yield p.relative_to(CORPUS).with_suffix("").as_posix(), p


def index(n):
    cache = RESULTS / f"ngram-index-{n}.json.gz"
    if cache.exists():
        return json.loads(gzip.open(cache, "rt").read())
    idx = {}
    for name, p in sources():
        t = toks(p.read_text(errors="replace"))
        for i in range(len(t) - n + 1):
            idx.setdefault(" ".join(t[i:i + n]), name)
    RESULTS.mkdir(exist_ok=True)
    gzip.open(cache, "wt").write(json.dumps(idx))
    return idx


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("scene")
    ap.add_argument("--n", type=int, default=10)
    a = ap.parse_args()
    idx = index(a.n)
    t = toks(pathlib.Path(a.scene).read_text(errors="replace"))
    hits = {}
    for i in range(len(t) - a.n + 1):
        gram = " ".join(t[i:i + a.n])
        if gram in idx:
            hits.setdefault(idx[gram], []).append((i, gram))
    total = sum(len(v) for v in hits.values())
    print(f"{a.scene}: {len(t)} words, {total} shared {a.n}-grams")
    for src, v in sorted(hits.items(), key=lambda kv: -len(kv[1])):
        print(f"  {src}: {len(v)} matches, first: ...{v[0][1]}...")
    if not hits:
        print("  no shared run of that length: nothing lifted")


if __name__ == "__main__":
    main()
