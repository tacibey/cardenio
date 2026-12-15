#!/usr/bin/env python3
"""Score generated scenes: claimed hand vs measured profile.

  python3 harness/score_scenes.py scenes/a/round-0.md [scenes/b/...]

For every scene in the file: the hand the room claimed ([S]/[F]/[S+F]), the
Delta distance to the Shakespeare and the Fletcher centroids, the verdict, the
near-copy count against the corpus, and the feedback metrics. Writes
results/scene-scores-<name>.csv and .md.
"""
import argparse
import csv
import pathlib
import re
import sys

sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent))
import metrics as MET
import nearcopy as NC
import stylometry as ST

ROOT = pathlib.Path(__file__).resolve().parent.parent
RESULTS = ROOT / "results"
CLAIM = re.compile(r"^\s*\[(S\+F|S|F)\]\s*(?:[-\u2014:]\s*(.*))?$", re.M)
HEAD = re.compile(r"(?m)^(?:#+\s*)?(?:ACT\s+[IVX]+[.,]?\s*)?(?:SCENE|Scene)\s+(\d+)\b.*$")


def split_scenes(text):
    heads = [(m.start(), m.group(1), m.group(0).strip()) for m in HEAD.finditer(text)]
    out = []
    for i, (pos, num, head) in enumerate(heads):
        end = heads[i + 1][0] if i + 1 < len(heads) else len(text)
        out.append((num, head, text[pos:end]))
    return out or [("1", "(whole)", text)]


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("files", nargs="+")
    ap.add_argument("--n", type=int, default=10)
    ap.add_argument("--name", default="scenes", help="one CSV named scene-scores-<name>.csv")
    ap.add_argument("--cap", type=int, default=0, help="cut every scene to its first N words (removes the length confound)")
    a = ap.parse_args()

    S, F = ST.shakespeare_ref(), ST.fletcher_windows()
    mu, sd = ST.pooled([S, F])
    cS, cF = ST.centroid(S, mu, sd), ST.centroid(F, mu, sd)
    idx = NC.index(a.n)

    all_rows = []
    for path in a.files:
        text = pathlib.Path(path).read_text()
        name = pathlib.Path(path).stem
        rows = []
        for num, head, body in split_scenes(text):
            if a.cap:
                body = " ".join(body.split()[:a.cap])
            claims = CLAIM.findall(body)
            clean = CLAIM.sub("", body)
            claimed = claims[-1] if claims else None
            f, n = ST.features(clean)
            dS, dF = ST.classify(f, mu, sd, cS, cF)
            t = NC.toks(clean)
            grams = [" ".join(t[i:i + a.n]) for i in range(max(0, len(t) - a.n + 1))]
            copied = sum(1 for g in grams if g in idx)
            m = MET.metrics(clean)
            rows.append({"arm_scene": f"{name}:{num}", "scene": num,
                         "claimed": claimed[0] if claimed else "-",
                         "words": n, "delta_S": round(dS, 3), "delta_F": round(dF, 3),
                         "verdict": "S" if dS < dF else "F",
                         "near_copy": copied,
                         "near_copy_pct": round(100 * copied / max(1, len(grams)), 1),
                         "fem": m["feminine_rate"], "em": m["em_over_them"], "ye": m["ye_over_you"]})
            print(f"{name} scene {num:>2s} claimed {rows[-1]['claimed']:>3s} "
                  f"dS={dS:.3f} dF={dF:.3f} -> {rows[-1]['verdict']}  copy {rows[-1]['near_copy_pct']}%")
        all_rows += rows
        agree = sum(r["claimed"].startswith(r["verdict"]) for r in rows if r["claimed"] != "-")
        print(f"  {agree}/{len(rows)} claimed hands agree with the measured verdict")
    RESULTS.mkdir(exist_ok=True)
    with open(RESULTS / f"scene-scores-{a.name}.csv", "w", newline="") as fh:
        w = csv.DictWriter(fh, fieldnames=list(all_rows[0]))
        w.writeheader()
        w.writerows(all_rows)
    print(f"wrote {RESULTS / f'scene-scores-{a.name}.csv'} ({len(all_rows)} scenes)")


if __name__ == "__main__":
    main()
