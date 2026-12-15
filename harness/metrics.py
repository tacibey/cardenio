#!/usr/bin/env python3
"""Feedback metrics for the author's room (never used as evidence).

  python3 harness/metrics.py scene1.txt scene2.txt ...

Per scene: words, verse/prose share, feminine-ending rate, and the
Fletcher/Shakespeare shibboleths ('em/them, ye/you, hath/has, doth/does).
These numbers may be shown to the writing arm, so they are excluded from the
final evaluation (see prereg/prereg-v1.md).
"""
import argparse
import json
import pathlib
import re

WEAK_END = re.compile(r"(ing|ed|tion|sion|ness|ment|ance|ence|able|ible|ly|er|est|eth)$", re.I)
SHIB = {"'em": re.compile(r"\b'em\b", re.I), "them": re.compile(r"\bthem\b", re.I),
        "ye": re.compile(r"\bye\b"), "you": re.compile(r"\byou\b", re.I),
        "hath": re.compile(r"\bhath\b", re.I), "has": re.compile(r"\bhas\b", re.I),
        "doth": re.compile(r"\bdoth\b", re.I), "does": re.compile(r"\bdoes\b", re.I)}


def metrics(text):
    lines = [l.strip() for l in text.split("\n") if l.strip()]
    spoken = [l for l in lines if not l.startswith("[") and not l.isupper()]
    verse = [l for l in spoken if len(l) < 72]
    prose = [l for l in spoken if len(l) >= 72]
    enders = [l for l in verse if l.split()]
    fem = [l for l in enders if WEAK_END.search(l.split()[-1].strip(".,;:!?)]"))]
    out = {"lines": len(spoken), "verse_lines": len(verse), "prose_lines": len(prose),
           "words": len(text.split()),
           "verse_share": round(len(verse) / max(1, len(spoken)), 2),
           "feminine_rate": round(len(fem) / max(1, len(enders)), 2)}
    for k, rx in SHIB.items():
        out[k] = len(rx.findall(text))
    out["em_over_them"] = round(out["'em"] / max(1, out["'em"] + out["them"]), 2)
    out["ye_over_you"] = round(out["ye"] / max(1, out["ye"] + out["you"]), 2)
    return out


if __name__ == "__main__":
    ap = argparse.ArgumentParser()
    ap.add_argument("files", nargs="+")
    a = ap.parse_args()
    for f in a.files:
        m = metrics(pathlib.Path(f).read_text(errors="replace"))
        print(f"{f}: {json.dumps(m)}")
