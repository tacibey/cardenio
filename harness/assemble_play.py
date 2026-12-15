#!/usr/bin/env python3
"""Assemble one arm's scene files into the play, with headings normalised.

  python3 harness/assemble_play.py --arm a

The room writes each scene well but numbers the headings by its own count
("ACT V. SCENE IX." after the seventh scene). This script keeps the text
untouched and only rewrites the heading to the frozen map's act and to a
sequential scene number inside that act. The hand label at the end of each scene
is kept as it was written.
"""
import argparse
import pathlib
import re

ROOT = pathlib.Path(__file__).resolve().parent.parent
HEADING = re.compile(r"(?m)^(?:#+\s*)?(?:ACT\s+[IVX]+[.,]?\s*)?(?:SCENE|Scene)\s+(?:\d+|[IVXLC]+)\b[^\n]*$")
TITLE = """# The History of Cardenio

A reconstruction in ten scenes for the King's Men, 1613, after Shelton's Don Quixote and Theobald's Double Falshood.

**An AI reconstruction by SubQ Savant 1.4. This is not Shakespeare's or Fletcher's text.**

The hand label at the end of each scene ([S], [F], [S+F]) is the author's room's own judgement;
it is tested, not trusted, in `REPORT.md` (function-word profiles, Burrows' Delta, near-copy scan).
The scene map is `plans/final-map.md`; the raw model output is `scenes/<arm>/scene-<n>.md`.

"""


def map_acts(path):
    acts, header = [], None
    for line in pathlib.Path(path).read_text().split("\n"):
        if line.strip().startswith("|"):
            cells = [c.strip() for c in line.strip().strip("|").split("|")]
            if header is None:
                header = cells
                continue
            if set("".join(cells)) <= set("-: "):
                continue
            row = dict(zip(header, cells))
            if row.get("scene", "").isdigit():
                acts.append(row["act"])
    return acts


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--arm", default="a")
    ap.add_argument("--map", default="plans/final-map.md")
    a = ap.parse_args()
    acts = map_acts(ROOT / a.map)
    out = [TITLE]
    per_act = {}
    for i in range(1, len(acts) + 1):
        p = ROOT / "scenes" / a.arm / f"scene-{i}.md"
        if not p.exists():
            continue
        text = p.read_text().strip()
        act = acts[i - 1]
        per_act[act] = per_act.get(act, 0) + 1
        heading = f"## ACT {act}, SCENE {per_act[act]}"
        m = HEADING.search(text)
        text = (text[:m.start()] + heading + text[m.end():]) if m else heading + "\n\n" + text
        out.append(text + "\n\n")
    dest = ROOT / "scenes" / f"cardenio-{a.arm.upper()}.md"
    dest.write_text("\n".join(out))
    print(f"wrote {dest} ({len(dest.read_text().split()):,} words, {len(acts)} scenes in the map)")


if __name__ == "__main__":
    main()
