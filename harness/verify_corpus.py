#!/usr/bin/env python3
"""Coverage check: is every source in the built corpus, in full?

For each source file, take N random 400-character samples, then look for each
sample inside the built corpus (position markers removed, whitespace collapsed).
A sample that is missing means the builder dropped or altered text.

  python3 harness/verify_corpus.py [--samples 10] [--seed 89]
"""
import argparse
import pathlib
import random
import re
import sys

sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent))
from build_corpus import clean

ROOT = pathlib.Path(__file__).resolve().parent.parent
CORPUS = ROOT / "corpus" / "cardenio.corpus.txt"
CORPUSDIR = ROOT / "corpus"
MARKER = re.compile(r"^\[[A-Za-z0-9_\-]+:\d+\]\n?", re.M)


def norm(s: str) -> str:
    return re.sub(r"\s+", " ", s)


def main() -> None:
    ap = argparse.ArgumentParser()
    ap.add_argument("--samples", type=int, default=10)
    ap.add_argument("--seed", type=int, default=89)
    a = ap.parse_args()
    rng = random.Random(a.seed)
    built = norm(MARKER.sub("", CORPUS.read_text(errors="replace")))
    files = [p for p in sorted(CORPUSDIR.rglob("*.txt")) if p != CORPUS]
    bad = 0
    for p in files:
        text = norm(clean(p.read_text(errors="replace")))
        if len(text) < 500:
            continue
        misses = 0
        for _ in range(a.samples):
            i = rng.randrange(0, len(text) - 400)
            sample = text[i:i + 400]
            if sample not in built:
                misses += 1
        if misses:
            bad += 1
            print(f"MISS {p.relative_to(CORPUSDIR)}  {misses}/{a.samples}")
    print(f"{'FAIL' if bad else 'PASS'}: {len(files)} sources, {a.samples} samples each, {bad} sources with misses")


if __name__ == "__main__":
    main()
