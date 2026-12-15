#!/usr/bin/env python3
"""Revise the play's scenes: the same room, its own draft, one brief.

  python3 harness/revise_scenes.py --arm a --scenes all

Reads scenes/<arm>/scene-<n>.md, asks for a revision, writes scenes/<arm>-rev/scene-<n>.md.
The original draft is kept. The revision brief is deliberately about the verse and
not about the story: the map is frozen.
"""
import argparse
import json
import pathlib
import sys
import time

sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent))
import run_arm as RA

ROOT = RA.ROOT

BRIEF = """You are the author's room of The History of Cardenio, revising your own draft of one scene.

Keep the action, the characters, the setting and the hand label. Do not add or drop plot. Revise the writing:

1. CUT filler archaism and broken phrases. If a line only sounds old ("still in you belighted", "the day grows manly"), replace it with something a speaker of the play could think, or cut it.
2. LET THE VERSE RUN ON. Too many lines end where the sentence ends. Where the thought runs on, let the line run on - enjambment, a hard short sentence after a long breath, a feminine ending where the sense trails off.
3. KEEP THE PROSE PROSE, and keep it clapped-out where a clown speaks.
4. LENGTH: keep it between 400 and 900 words.
5. End with the same one-line hand label and the one thing that justifies it.

Return only the revised scene: heading, stage direction, the scene, then the hand label. No preface, no note on what you changed.

The memory in this session holds the corpus you are drawing on: Shakespeare, the Beaumont and Fletcher canon, Shelton's Don Quixote, Double Falshood. Nothing after 1613 is lived memory; mark any later fact [report].

THE DRAFT

"""


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--arm", default="a")
    ap.add_argument("--scenes", default="all")
    ap.add_argument("--effort", default="low")
    ap.add_argument("--max-tokens", type=int, default=16384)
    ap.add_argument("--timeout", type=int, default=1800)
    ap.add_argument("--note", default="", help="one extra line for every scene")
    ap.add_argument("--force", action="store_true")
    a = ap.parse_args()
    RA.TIMEOUT = a.timeout

    src = ROOT / "scenes" / a.arm
    dst = ROOT / "scenes" / f"{a.arm}-rev"
    dst.mkdir(parents=True, exist_ok=True)
    wanted = sorted(int(p.stem.split("-")[1]) for p in src.glob("scene-*.md")) if a.scenes == "all" \
        else [int(x) for x in a.scenes.replace(" ", "").split(",")]
    for n in wanted:
        p = src / f"scene-{n}.md"
        if not p.exists():
            print(f"scene {n}: no draft")
            continue
        out = dst / f"scene-{n}.md"
        if out.exists() and not a.force:
            print(f"scene {n}: revised already, skipping")
            continue
        task = BRIEF + p.read_text().strip() + (f"\n\nONE MORE THING FOR THIS SCENE\n{a.note}" if a.note else "")
        msgs, ck, _, _ = RA.arm_a(task)
        t0 = time.time()
        resp = RA.ask(msgs, a.max_tokens, a.effort, cache_key=ck)
        text = resp["choices"][0]["message"].get("content") or ""
        out.write_text(text)
        (dst / f"scene-{n}.json").write_text(json.dumps(resp, indent=1))
        print(f"scene {n}: {len(text.split())} words, {resp.get('usage')}, {round(time.time()-t0)}s -> {out}")


if __name__ == "__main__":
    main()
