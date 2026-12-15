#!/usr/bin/env python3
"""Write the play scene by scene, each scene one request with the whole memory.

  python3 harness/write_scenes.py --map plans/final-map.md --arm a --scenes 1-10
  python3 harness/write_scenes.py --map plans/final-map.md --arm b --scenes 3 --rounds 2

Arm A: the corpus in one request (cached prefix, so each scene reuses the prefill).
Arm B: the corpus only by search; same kernel, same scene task.
Arm C: the kernel alone.

One file per scene under scenes/<arm>/: scene-<n>.md and scene-<n>.json.
A scene already written is skipped unless --force is given.
"""
import argparse
import json
import pathlib
import re
import sys
import time

sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent))
import run_arm as RA

ROOT = RA.ROOT
TASK = ROOT / "tasks" / "write-scene.md"
OUT = ROOT / "scenes"


def map_rows(path):
    rows, header = [], None
    for line in pathlib.Path(path).read_text().split("\n"):
        if line.strip().startswith("|"):
            cells = [c.strip() for c in line.strip().strip("|").split("|")]
            if header is None:
                header = cells
                continue
            if set("".join(cells)) <= set("-: "):
                continue
            rows.append(dict(zip(header, cells)))
        elif rows:
            break
    return rows


def scene_brief(row):
    return "\n".join(f"- {k}: {v}" for k, v in row.items() if k and v)


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--map", required=True)
    ap.add_argument("--arm", default="a", choices="abc")
    ap.add_argument("--scenes", default="all", help="e.g. 1-10, 3, 5-6")
    ap.add_argument("--rounds", type=int, default=2, help="search rounds for arm b")
    ap.add_argument("--effort", default="low")
    ap.add_argument("--max-tokens", type=int, default=16384)
    ap.add_argument("--timeout", type=int, default=3600)
    ap.add_argument("--force", action="store_true")
    a = ap.parse_args()

    RA.TIMEOUT = a.timeout
    rows = map_rows(a.map)
    wanted = []
    if a.scenes == "all":
        wanted = list(range(1, len(rows) + 1))
    else:
        for part in a.scenes.split(","):
            part = part.strip()
            if "-" in part:
                lo, hi = part.split("-")
                wanted += list(range(int(lo), int(hi) + 1))
            elif part:
                wanted.append(int(part))
    outdir = OUT / a.arm
    outdir.mkdir(parents=True, exist_ok=True)
    maptext = pathlib.Path(a.map).read_text()
    tmpl = TASK.read_text()

    for n in wanted:
        if n < 1 or n > len(rows):
            print(f"scene {n}: not in the map")
            continue
        dest = outdir / f"scene-{n}.md"
        if dest.exists() and not a.force:
            print(f"scene {n}: already written, skipping ({dest})")
            continue
        task = tmpl.replace("<<<MAP>>>", maptext).replace(
            "<<<SCENE>>>", f"Scene {n} of the map:\n\n{scene_brief(rows[n - 1])}")
        t0 = time.time()
        if a.arm == "b":
            log = []
            msgs, _, _, _ = RA.run_b(task, a.rounds, log)
            resp = RA.ask(msgs, a.max_tokens, a.effort)
        elif a.arm == "a":
            msgs, ck, _, _ = RA.arm_a(task)
            resp = RA.ask(msgs, a.max_tokens, a.effort, cache_key=ck)
        else:
            msgs, _, _, _ = RA.arm_c(task)
            resp = RA.ask(msgs, a.max_tokens, a.effort)
        text = resp["choices"][0]["message"].get("content") or ""
        dest.write_text(text)
        (outdir / f"scene-{n}.json").write_text(json.dumps(resp, indent=1))
        print(f"scene {n}: {len(text.split())} words, {resp.get('usage')}, "
              f"{round(time.time() - t0)}s -> {dest}")


if __name__ == "__main__":
    main()
