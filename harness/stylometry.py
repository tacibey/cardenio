#!/usr/bin/env python3
"""Stylometry for the Cardenio project: function words, Burrows' Delta, a two-author
nearest-centroid classifier, and the G1 calibration.

  python3 harness/stylometry.py --calibrate      # G1: can the test tell S from F?
  python3 harness/stylometry.py --df-profile      # Double Falshood, scene by scene

References
  S: Shakespeare solo scenes (Henry VIII, Two Noble Kinsmen and Pericles left out)
  F: windows of the Beaumont & Fletcher volumes (the canon is mixed, see REPORT)

The classifier is deliberately dumb and auditable: z-score the function-word
frequencies against the pooled reference, then take the mean absolute distance
to the Shakespeare and the Fletcher centroid. Shorter distance wins.
"""
import argparse
import json
import math
import pathlib
import re
import statistics

import scenes as SC

ROOT = pathlib.Path(__file__).resolve().parent.parent
CORPUS = ROOT / "corpus"
RESULTS = ROOT / "results"

FUNC = """a about above after again against all am an and any are as at be because been before being
below between both but by can could did do does doing down during each few for from further had has
have having he her here hers herself him himself his how i if in into is it its itself just me more
most my myself no nor not now of off on once only or other our ours ourselves out over own same she
should so some such than that the their theirs them themselves then there these they this those
through to too under until up very was we were what when where which while who whom why will with
would you your yours yourself yourselves""".split()

COWRITTEN = {"king-henry-the-eighth", "the-two-noble-kinsmen", "pericles-prince-of-tyre"}
WORD = re.compile(r"[a-z']+")


def words(text):
    return WORD.findall(text.lower())


def features(text):
    w = words(text)
    n = len(w) or 1
    counts = {f: 0 for f in FUNC}
    for t in w:
        if t in counts:
            counts[t] += 1
    return {f: 1000.0 * c / n for f, c in counts.items()}, n


def shakespeare_ref(min_words=300):
    out = []
    for sc in SC.shakespeare_scenes():
        if sc["work"] in COWRITTEN:
            continue
        f, n = features(sc["text"])
        if n >= min_words:
            out.append({"work": sc["work"], "act": sc["act"], "scene": sc["scene"], "n": n, "f": f})
    return out


NOTE = re.compile(r"\bll?\.\s*\d|^\s*\[[A-Za-z ]+\]|^\s*\d+\s*$")


def fletcher_windows(size=2500):
    out = []
    for p in sorted((CORPUS / "fletcher").glob("*.txt")):
        lines = p.read_text(errors="replace").split("\n")
        buf, buf_n = [], 0
        for line in lines:
            buf.append(line)
            buf_n += len(line.split())
            if buf_n >= size:
                text = "\n".join(buf)
                notes = sum(1 for l in buf if NOTE.search(l))
                if notes / max(1, len(buf)) < 0.10:
                    f, n = features(text)
                    out.append({"work": p.stem, "n": n, "f": f})
                buf, buf_n = [], 0
    return out


def pooled(refs):
    """Common z-score space for every author: mean and sd over the pooled reference."""
    allr = [r for ref in refs for r in ref]
    keys = list(FUNC)
    mu = {k: statistics.mean(r["f"][k] for r in allr) for k in keys}
    sd = {k: (statistics.pstdev([r["f"][k] for r in allr]) or 1.0) for k in keys}
    return mu, sd


def centroid(ref, mu, sd):
    return {k: statistics.mean((r["f"][k] - mu[k]) / sd[k] for r in ref) for k in FUNC}


def delta(f, mu, sd, cen):
    return sum(abs((f[k] - mu[k]) / sd[k] - cen[k]) for k in FUNC) / len(FUNC)


def classify(f, mu, sd, cS, cF):
    return delta(f, mu, sd, cS), delta(f, mu, sd, cF)


def calibrate():
    S = shakespeare_ref()
    F = fletcher_windows()
    print(f"S reference: {len(S)} scenes, {sum(r['n'] for r in S):,} words")
    print(f"F reference: {len(F)} windows, {sum(r['n'] for r in F):,} words")
    mu, sd = pooled([S, F])
    cS, cF = centroid(S, mu, sd), centroid(F, mu, sd)

    # sanity: hold out one Shakespeare play at a time from the S centroid
    works = sorted({r["work"] for r in S})
    right = wrong = 0
    for w in works:
        rest = [r for r in S if r["work"] != w]
        cc = centroid(rest, mu, sd)
        for r in [x for x in S if x["work"] == w]:
            dS, dF = classify(r["f"], mu, sd, cc, cF)
            right += dS < dF
            wrong += dS >= dF
    print(f"leave-one-play-out (Shakespeare scenes vs Fletcher windows): "
          f"{right}/{right + wrong} called Shakespeare ({100 * right / max(1, right + wrong):.1f}%)")

    # the other side: half the Fletcher windows as reference, the other half as queries
    half = len(F) // 2
    cF2 = centroid(F[:half], mu, sd)
    f_right = sum(classify(r["f"], mu, sd, cS, cF2)[1] < classify(r["f"], mu, sd, cS, cF2)[0]
                  for r in F[half:])
    print(f"held-out Fletcher windows called Fletcher: {f_right}/{len(F) - half} "
          f"({100 * f_right / max(1, len(F) - half):.1f}%)")

    # G1: the co-written plays, scene by scene
    print("\nG1 - co-written scenes (these plays were NOT in either reference):")
    rows = []
    for sc in SC.shakespeare_scenes():
        if sc["work"] not in COWRITTEN:
            continue
        f, n = features(sc["text"])
        if n < 200:
            continue
        dS, dF = classify(f, mu, sd, cS, cF)
        verdict = "S" if dS < dF else "F"
        rows.append({"work": sc["work"], "act": sc["act"], "scene": sc["scene"], "n": n,
                     "dS": round(dS, 3), "dF": round(dF, 3), "verdict": verdict})
        print(f"  {sc['work'][:34]:34s} {str(sc['act']):>3s}.{str(sc['scene']):<3s} {n:5d}w "
              f"dS={dS:.3f} dF={dF:.3f} -> {verdict}")
    share = sum(r["verdict"] == "F" for r in rows) / max(1, len(rows))
    print(f"  scenes called Fletcher: {share:.0%} of {len(rows)}")
    RESULTS.mkdir(exist_ok=True)
    (RESULTS / "g1-calibration.json").write_text(json.dumps(rows, indent=1))
    print(f"  saved {RESULTS / 'g1-calibration.json'}")


def df_profile():
    S = shakespeare_ref()
    F = fletcher_windows()
    mu, sd = pooled([S, F])
    cS, cF = centroid(S, mu, sd), centroid(F, mu, sd)
    text = (CORPUS / "double_falshood" / "double_falshood_1728.txt").read_text(errors="replace")
    chunks, size = [], 1200
    ws = text.split()
    for i in range(0, len(ws), size):
        chunks.append(" ".join(ws[i:i + size]))
    print("Double Falshood (1728), 1,200-word windows:")
    for i, c in enumerate(chunks):
        f, n = features(c)
        if n < 400:
            continue
        dS, dF = classify(f, mu, sd, cS, cF)
        print(f"  window {i:2d} {n:5d}w dS={dS:.3f} dF={dF:.3f} -> {'S' if dS < dF else 'F'}")


if __name__ == "__main__":
    ap = argparse.ArgumentParser()
    ap.add_argument("--calibrate", action="store_true")
    ap.add_argument("--df-profile", action="store_true")
    a = ap.parse_args()
    if a.calibrate:
        calibrate()
    elif a.df_profile:
        df_profile()
    else:
        ap.print_help()
