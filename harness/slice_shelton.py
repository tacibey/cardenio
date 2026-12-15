#!/usr/bin/env python3
"""Slice Shelton's Don Quixote Part I down to the Cardenio span.

Why a slice: the play draws on the Cardenio / Dorotea / Lucinda episodes only.
Keeping the whole of Part I (1.8 MB) would push the corpus past 3M tokens and
dilute the source-fidelity signal. The slice is recorded here, line by line, so
it can be audited and repeated:

  vol 1, lines 9576-end   from "CHAPTER X. Wherein is prosecuted the Adventure of
                          Sierra Morena" (Cardenio's story begins) to the end of
                          the volume
  vol 2, lines 1-1350     from the start of the volume to the end of the inn
                          reunion (Don Fernando and Luscinda arrive, the pairs
                          are reconciled) and its immediate aftermath

Run:  python3 harness/slice_shelton.py
"""
import pathlib

ROOT = pathlib.Path(__file__).resolve().parent.parent
SRC = ROOT / "corpus" / "cervantes_shelton"
DST = ROOT / "corpus" / "cervantes_shelton_sliced"
RANGES = {"shelton_dq_vol1.txt": (9578, None), "shelton_dq_vol2.txt": (0, 1350)}


def main() -> None:
    DST.mkdir(parents=True, exist_ok=True)
    pieces = []
    for name, (start, end) in RANGES.items():
        lines = (SRC / name).read_text(errors="replace").split("\n")
        pieces.append("\n".join(lines[start:end]))
    out = DST / "shelton-part1-cardenio.txt"
    out.write_text("\n".join(pieces))
    print(f"wrote {out} ({out.stat().st_size:,} bytes)")


if __name__ == "__main__":
    main()
