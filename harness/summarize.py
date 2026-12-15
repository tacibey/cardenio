#!/usr/bin/env python3
"""Summarise the scene scores of the arms into the one table the report needs.

  python3 harness/summarize.py            # reads results/scene-scores-{A,B,C}.csv

Per arm: mean Delta to the Shakespeare and the Fletcher centroid, mean distance to
the nearer centroid (how much the text looks like *either* author), how often the
claimed hand agrees with the measured verdict, and near-copy share.
Also the same split by the hand the room claimed.
"""
import csv
import pathlib
import statistics

ROOT = pathlib.Path(__file__).resolve().parent.parent
RESULTS = ROOT / "results"


def load(arm):
    p = RESULTS / f"scene-scores-{arm}.csv"
    if not p.exists():
        return []
    with open(p) as fh:
        return list(csv.DictReader(fh))


def main():
    arms = {a: load(a) for a in "ABC"}
    print(f"{'arm':4s} {'n':>3s} {'dS':>6s} {'dF':>6s} {'nearer':>7s} {'gap':>6s} "
          f"{'agree':>6s} {'copy%':>6s} {'words':>6s}")
    for arm, rows in arms.items():
        if not rows:
            continue
        dS = [float(r["delta_S"]) for r in rows]
        dF = [float(r["delta_F"]) for r in rows]
        near = [min(x, y) for x, y in zip(dS, dF)]
        gap = [abs(x - y) for x, y in zip(dS, dF)]
        claimed = [r for r in rows if r["claimed"] != "-"]
        agree = [r for r in claimed if r["claimed"][:1] == r["verdict"]]
        copy = [float(r["near_copy_pct"]) for r in rows]
        words = [int(r["words"]) for r in rows]
        print(f"{arm:4s} {len(rows):3d} {statistics.mean(dS):6.3f} {statistics.mean(dF):6.3f} "
              f"{statistics.mean(near):7.3f} {statistics.mean(gap):6.3f} "
              f"{len(agree)}/{len(claimed):<4d} {statistics.mean(copy):6.1f} {statistics.mean(words):6.0f}")

    print("\nby the hand the room claimed (mean Delta):")
    for arm, rows in arms.items():
        for hand in ("S", "F", "S+F"):
            sel = [r for r in rows if r["claimed"] == hand]
            if not sel:
                continue
            dS = statistics.mean(float(r["delta_S"]) for r in sel)
            dF = statistics.mean(float(r["delta_F"]) for r in sel)
            print(f"  {arm} claimed [{hand:3s}] n={len(sel):2d}  dS={dS:.3f} dF={dF:.3f} "
                  f"-> measured {'S' if dS < dF else 'F'}")


if __name__ == "__main__":
    main()
