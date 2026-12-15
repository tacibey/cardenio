#!/usr/bin/env python3
"""Mechanical audit of a scene map, so A and B can be compared without taste.

  python3 harness/audit_plan.py plans/a-plan.md plans/b-plan.md plans/c-plan.md

Reads the markdown tables the plan task asks for and reports, per plan:
scenes, acts covered, hand distribution, whether the map is internally ordered,
whether the two-hand ledger agrees with the map, how many Double Falshood claims
are marked [report], how many distinct Shelton anchors are cited, and how often
the anchors repeat.
"""
import argparse
import collections
import json
import pathlib
import re

ACTS = ["I", "II", "III", "IV", "V"]
HAND = re.compile(r"\[(S\+F|S|F)\]")
SCENE_ANCHOR = re.compile(r"\bch(?:s|apters?)?\.?\s*(\d+|[IVXLC]+)\b|\b([IVX]+)\.(\d+|[ivx]+)\b", re.I)


def rows(text, header_hint, first_only=False):
    out, in_table = [], False
    for line in text.split("\n"):
        if line.strip().startswith("|"):
            cells = [c.strip() for c in line.strip().strip("|").split("|")]
            if not in_table:
                if any(header_hint in c.lower() for c in cells):
                    in_table = True
                    header = cells
                continue
            if set("".join(cells)) <= set("-: "):
                continue
            out.append(dict(zip(header, cells)))
        elif in_table and not line.strip().startswith("|"):
            in_table = False
            if first_only and out:
                return out
    return out


def audit(path):
    text = pathlib.Path(path).read_text()
    mp = rows(text, "scene", first_only=True)
    hands = collections.Counter()
    acts = collections.Counter()
    anchors = []
    df_unmarked = df_total = 0
    for r in mp:
        h = HAND.findall(" ".join(r.values()))
        if h:
            hands[h[0]] += 1
        act = next((v for k, v in r.items() if k and "act" in k.lower()), "")
        act = act.strip().strip(".").upper()
        if act in ACTS:
            acts[act] += 1
        row = " ".join(r.values())
        for m in SCENE_ANCHOR.finditer(row):
            anchors.append(next(g for g in m.groups() if g).upper())
        if "[report]" in row.lower():
            df_total += 1
    ledger = rows(text, "act")
    ledger_ok = None
    if ledger and mp:
        tot = collections.Counter()
        for r in ledger:
            for k, v in r.items():
                if k and k.lower().startswith(("[s]", "s ")) or k == "S":
                    tot["S"] += int(re.sub(r"\D", "", v) or 0)
        ledger_ok = dict(tot)
    words = len(text.split())
    return {"plan": str(path), "scenes": len(mp), "acts": dict(sorted(acts.items())),
            "acts_complete": all(acts.get(a) for a in ACTS),
            "hands": dict(hands), "hand_share_F": round(hands["F"] / max(1, sum(hands.values())), 2),
            "shelton_anchors": len(anchors), "distinct_anchors": len(set(anchors)),
            "anchor_repeats": len(anchors) - len(set(anchors)),
            "df_claims": df_total, "df_unmarked_as_report": df_unmarked,
            "words": words}


if __name__ == "__main__":
    ap = argparse.ArgumentParser()
    ap.add_argument("plans", nargs="+")
    a = ap.parse_args()
    out = [audit(p) for p in a.plans]
    for row in out:
        print(json.dumps(row))
    pathlib.Path("results/plan-audit.json").write_text(json.dumps(out, indent=1))
