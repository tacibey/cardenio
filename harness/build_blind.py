#!/usr/bin/env python3
"""The blind test page: one real Shakespeare scene, one A scene, one C scene.

  python3 harness/build_blind.py --out deploy/public/blind.html

Three excerpts, shuffled with a fixed seed, labelled X, Y and Z. Each one hides its
answer (and its stylometric numbers) behind a <details>, no JavaScript. The real
scene is an unmemorable one from a late play, so the answer cannot come from
recognition alone.
"""
import argparse
import csv
import html
import pathlib
import random
import sys

sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent))
import build_site as BS
import scenes as SC
import stylometry as ST

ROOT = pathlib.Path(__file__).resolve().parent.parent
RESULTS = ROOT / "results"
REAL_PLAY, REAL_ACT, REAL_SCENE = "cymbeline", "III", "4"
WORDS = 230


def shakespeare_scene():
    for sc in SC.shakespeare_scenes():
        if sc["work"] == REAL_PLAY and str(sc["act"]).upper() == REAL_ACT and str(sc["scene"]) == REAL_SCENE:
            return sc["text"]
    raise SystemExit("real scene not found")


def arm_scene(arm, n=5):
    rev = ROOT / "scenes" / f"{arm}-rev" / f"scene-{n}.md"
    p = rev if rev.exists() else ROOT / "scenes" / arm / f"scene-{n}.md"
    return p.read_text()


def trim(text, words=WORDS):
    lines, total, out = text.split("\n"), 0, []
    for line in lines:
        if line.startswith("#") or line.strip().startswith("**") or line.strip().startswith("The hand"):
            continue
        out.append(line)
        total += len(line.split())
        if total >= words:
            break
    return "\n".join(out).strip()


def scores(arm):
    rev = RESULTS / f"scene-scores-{arm}-rev-cap500.csv"
    rows = list(csv.DictReader(open(rev if rev.exists() else RESULTS / f"scene-scores-{arm}.csv")))
    r = rows[4]  # scene 5
    return f"Delta to Shakespeare {float(r['delta_S']):.3f}, to Fletcher {float(r['delta_F']):.3f}"


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--out", default="deploy/public/blind.html")
    a = ap.parse_args()

    S, F = ST.shakespeare_ref(), ST.fletcher_windows()
    mu, sd = ST.pooled([S, F])
    cS, cF = ST.centroid(S, mu, sd), ST.centroid(F, mu, sd)
    real = trim(shakespeare_scene())
    rf, _ = ST.features(real)
    rdS, rdF = ST.classify(rf, mu, sd, cS, cF)

    entries = [
        {"text": trim(shakespeare_scene()), "who": "William Shakespeare",
         "kind": "A real scene, Cymbeline III.4 (no memory needed - it is the corpus itself)",
         "num": f"Delta to Shakespeare {rdS:.3f}, to Fletcher {rdF:.3f}"},
        {"text": trim(arm_scene("a")), "who": "arm A - memory in mind",
         "kind": "Written with all of Shakespeare, Fletcher, Shelton and Double Falshood in one request",
         "num": scores("A")},
        {"text": trim(arm_scene("c")), "who": "arm C - persona only",
         "kind": "Written with nothing but a kernel that says what the room is",
         "num": scores("C")},
    ]
    rng = random.Random(89)
    rng.shuffle(entries)
    labels = "XYZ"
    cards = []
    for label, e in zip(labels, entries):
        cards.append(f"""
<section class="scene">
  <h2>{label}</h2>
  <div class="verse">{html.escape(e['text'])}</div>
  <details><summary>Reveal {label}</summary>
    <p><strong>{html.escape(e['who'])}</strong><br>{html.escape(e['kind'])}<br>{html.escape(e['num'])}</p>
  </details>
</section>""")

    page = f"""<!doctype html>
<html lang="en"><head><meta charset="utf-8">
<meta name="viewport" content="width=device-width,initial-scale=1">
<title>Cardenio - the blind test</title>
<style>{BS.CSS}
details{{margin-top:14px;font-size:15px;color:var(--faded)}}
summary{{cursor:pointer;font-family:ui-sans-serif,system-ui,sans-serif;font-size:13px;letter-spacing:.06em;text-transform:uppercase}}
details p{{margin:10px 0 0;font-size:15px;line-height:1.5}}
a{{color:inherit}}
</style></head>
<body><main>
<span class="label">Blind test</span>
<h1>Which one is Shakespeare?</h1>
<p class="sub">Three excerpts of about 230 words. One is a real scene; one was written by a machine
holding the whole canon in one request; one by a machine with only a persona prompt.
No JavaScript: the answers are under each excerpt.</p>
{''.join(cards)}
<footer>Back to <a href="./">Cardenio</a>. The numbers are Burrows' Delta against the
Shakespeare and Fletcher centroids, from <code>results/scene-scores-*.csv</code>.
Lower is closer. Real Shakespeare scenes sit around 0.5-0.9.</footer>
</main></body></html>"""
    out = ROOT / a.out
    out.write_text(page)
    print(f"wrote {out} ({len(page):,} bytes); order: " +
          ", ".join(f"{l}={e['who']}" for l, e in zip(labels, entries)))


if __name__ == "__main__":
    main()
