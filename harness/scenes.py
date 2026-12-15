#!/usr/bin/env python3
"""Scene extraction for the Cardenio corpus.

  python3 harness/scenes.py --list

Shakespeare: one file per work, scenes marked "ACT I" / "SCENE I." by the
Gutenberg edition.

Fletcher volumes: each play restarts at "ACT I"; the title is the block of
capitalised lines just before it. Scenes are marked "SCENE I" inside a play.

Returns scene dicts: {work, author_hint, act, scene, text}.
"""
import argparse
import pathlib
import re

ROOT = pathlib.Path(__file__).resolve().parent.parent
CORPUS = ROOT / "corpus"

ACT = re.compile(r"^\s*(ACT|Act|ACTUS)\s+([IVX]+|Primus|1)\b")
SCENE = re.compile(r"^\s*(SCENE|Scene|SCENA|Scena)\s+([IVX]+|\d+)\b")
CAPS = re.compile(r"^[A-Z][A-Z0-9 ,'’\-\.&:;!?]{2,45}$")


def _scenes(lines, work, author_hint):
    act, scene, buf, out = None, 0, [], []
    started = False
    for line in lines:
        ma, ms = ACT.match(line), SCENE.match(line)
        if ma:
            act = ma.group(2)
            scene = 0
            started = True
        elif ms and started:
            scene += 1
        if (ma or ms) and started and buf:
            out.append({"work": work, "author_hint": author_hint, "act": act,
                        "scene": scene or len(out) + 1, "text": "\n".join(buf)})
            buf = []
            continue
        if started:
            buf.append(line)
    if buf:
        out.append({"work": work, "author_hint": author_hint, "act": act,
                    "scene": scene or len(out) + 1, "text": "\n".join(buf)})
    return out


def shakespeare_scenes():
    out = []
    for p in sorted((CORPUS / "shakespeare").glob("*.txt")):
        out += _scenes(p.read_text(errors="replace").split("\n"), p.stem, "shakespeare")
    return out


ACT_WORD = {"primus": 1, "secundus": 2, "tertius": 3, "quartus": 4, "quintus": 5,
            "first": 1, "second": 2, "third": 3, "fourth": 4, "fifth": 5}
ROMAN = {"i": 1, "ii": 2, "iii": 3, "iv": 4, "v": 5, "vi": 6,
         "1": 1, "2": 2, "3": 3, "4": 4, "5": 5, "6": 6}
ACT_ANY = re.compile(r"(?i)^\s*(?:actus\s+([a-z]+)|act\s+([ivx]+|\d)\b)")


def act_number(line):
    if len(line) > 60:
        return None
    m = ACT_ANY.match(line)
    if not m:
        return None
    tok = (m.group(1) or m.group(2) or "").lower()
    return ACT_WORD.get(tok) or ROMAN.get(tok)


def fletcher_plays():
    """Split the Beaumont & Fletcher volumes into plays.

    The editions spell act headings as "Actus Primus. Scena Prima." or "ACT I",
    so a play is the stretch between two headings whose act number goes back to
    one (or after act five).
    """
    plays = []
    for p in sorted((CORPUS / "fletcher").glob("*.txt")):
        lines = p.read_text(errors="replace").split("\n")
        starts, prev = [], 0
        for i, line in enumerate(lines):
            n = act_number(line)
            if n is None:
                continue
            if n == 1 and prev != 1 or (prev and n <= prev):
                if not starts or i - starts[-1] > 50:
                    starts.append(i)
            prev = n
        for k, st in enumerate(starts):
            end = starts[k + 1] if k + 1 < len(starts) else len(lines)
            plays.append({"volume": p.stem, "title": _title(lines, st) or f"play{k+1}",
                          "start": st, "end": end, "lines": lines[st:end]})
    return plays


def _title(lines, start):
    block = []
    for line in reversed(lines[max(0, start - 45):start]):
        s = line.strip()
        if not s:
            if block:
                break
            continue
        if CAPS.match(s) or s in ("OF", "THE"):
            block.append(s)
        elif block:
            break
    return " ".join(reversed(block)).strip(" .")


def fletcher_scenes():
    out = []
    for play in fletcher_plays():
        out += _scenes(play["lines"], f'{play["volume"]}:{play["title"]}', "fletcher")
    return out


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--list", action="store_true")
    a = ap.parse_args()
    if a.list:
        for play in fletcher_plays():
            words = len(" ".join(play["lines"]).split())
            print(f'{play["volume"]:14s} {play["title"][:60]:60s} {words:7,d} words')
        s = shakespeare_scenes()
        print(f"\nshakespeare: {len(s)} scenes from {len({x['work'] for x in s})} works")
        print(f"fletcher:    {len(fletcher_scenes())} scenes")


if __name__ == "__main__":
    main()
