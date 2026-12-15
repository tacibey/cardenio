#!/usr/bin/env python3
"""The author's room: write the play from the frozen map, audit it, revise once.

  python3 harness/author_room.py --map plans/a-plan.md --arm a --rounds 2

Round 0: the arm writes every scene of the map in one request (arm A can hold the
whole play; arm B is run scene by scene elsewhere).
Round 1..n: the feedback metrics (harness/metrics.py) are handed back with the
draft and the room is asked to revise only what the report justifies.

Every round is saved under scenes/<arm>/round-<n>.md with its run log.
Feedback metrics are never used for the final judgement (see prereg-v1).
"""
import argparse
import json
import pathlib
import re
import sys
import time

sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent))
import metrics as MET
import run_arm as RA

ROOT = RA.ROOT
TASK = ROOT / "tasks" / "write-play.md"
SCENES = ROOT / "scenes"
HEAD = re.compile(r"(?m)^(?:#+\s*)?(?:ACT\s+[IVX]+[.,]?\s*)?SCENE\s+\d+\b.*$")


def split_scenes(text):
    parts = HEAD.split(text)
    heads = HEAD.findall(text)
    return list(zip(heads, parts[1:])) if heads else [("(whole)", text)]


def report(text):
    rows = []
    for head, body in split_scenes(text):
        m = MET.metrics(body)
        rows.append(f"- {head.strip()[:80]}: {m['words']}w verse {m['verse_share']} "
                    f"fem {m['feminine_rate']} 'em/them {m['em_over_them']} ye/you {m['ye_over_you']}")
    return "\n".join(rows)


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--map", required=True)
    ap.add_argument("--arm", default="a", choices="ac")
    ap.add_argument("--rounds", type=int, default=2)
    ap.add_argument("--max-tokens", type=int, default=65536)
    ap.add_argument("--effort", default="high")
    a = ap.parse_args()

    outdir = SCENES / a.arm
    outdir.mkdir(parents=True, exist_ok=True)
    task = TASK.read_text().replace("<<<MAP>>>", pathlib.Path(a.map).read_text())
    msgs = [{"role": "user", "content": task}]
    draft = None
    for r in range(a.rounds):
        if r == 0:
            resp = RA.ask(msgs, a.max_tokens, a.effort)
        else:
            rep = report(draft)
            msgs += [{"role": "assistant", "content": draft},
                     {"role": "user", "content":
                      "Audit of the draft (feedback metrics - these may be gamed, so revise only "
                      "where the report shows a real fault, and never at the cost of the verse):\n\n"
                      + rep + "\n\nRevise the play. Keep every heading and every hand label. "
                      "Return the whole play, not the changed scenes."}]
            resp = RA.ask(msgs, a.max_tokens, a.effort)
        draft = resp["choices"][0]["message"].get("content") or ""
        stamp = time.strftime("%Y%m%d-%H%M%S")
        (outdir / f"round-{r}.md").write_text(draft)
        (outdir / f"round-{r}.json").write_text(json.dumps(resp, indent=1))
        print(f"round {r}: {len(draft.split())} words, usage {resp.get('usage')}, "
              f"{resp.get('_elapsed_s')}s -> {outdir / f'round-{r}.md'}")
        if not draft.strip():
            print("empty answer, stopping")
            break
    if draft:
        print("\naudit of the last round:\n" + report(draft))


if __name__ == "__main__":
    main()
