#!/usr/bin/env python3
"""Deterministic Cardenio corpus builder.

Sources -> one corpus file with a manifest, position markers and a colophon.

  python3 harness/build_corpus.py

Every source is recorded with its sha256[:16], size and estimated tokens. Every
100th line of a source carries a position marker `[<source>:<line>]` so a claim
about the corpus can be traced back to a line. The colophon states what is NOT
included, so absence claims have a scope.

Layout under corpus/:
  shakespeare/            one file per work (public-domain text, split by split_shakespeare.py)
  fletcher/               Beaumont & Fletcher, Cambridge edition (Waller), 10 vols, Gutenberg
  cervantes_shelton/      Shelton's 1612 Don Quixote Part I, sliced to the Cardenio span
  double_falshood/        Theobald, The Double Falshood (1728), Internet Archive scan
"""
import hashlib
import json
import pathlib
import re

ROOT = pathlib.Path(__file__).resolve().parent.parent
CORPUS = ROOT / "corpus"
OUT = CORPUS / "cardenio.corpus.txt"
MANIFEST = CORPUS / "manifest.json"
MARK_EVERY = 100

SECTIONS = [
    ("SHAKESPEARE", "shakespeare"),
    ("FLETCHER (Beaumont and Fletcher, Cambridge ed., ed. A. R. Waller)", "fletcher"),
    ("CERVANTES, trans. Thomas Shelton (1612), Don Quixote Part I, Cardenio span", "cervantes_shelton"),
    ("THEOBALD, Double Falshood (1728)", "double_falshood"),
]

NOT_INCLUDED = [
    "Arden 2010 edition of Double Falsehood, Gary Taylor's Cardenio, the RSC/Doran text",
    "(all in copyright; they are the reconstructions this project must not reproduce)",
    "The Spanish original of Don Quixote I (Ormsby's English translation is also left out:",
    "Shelton 1612 is the only translation the two playwrights could have read)",
    "Dickens, The Mystery of Edwin Drood (belongs to an unrelated idea)",
]


PG_START = re.compile(r"\*\*\* START OF (?:THE|THIS) PROJECT GUTENBERG EBOOK.*?\*\*\*", re.S)
PG_END = re.compile(r"\*\*\* END OF (?:THE|THIS) PROJECT GUTENBERG EBOOK.*", re.S)


def clean(text: str) -> str:
    """Strip licence boilerplate and OCR junk; leave the author's words alone."""
    text = text.replace("\r\n", "\n").replace("\r", "\n")
    m = PG_START.search(text)
    if m:
        text = text[m.end():]
    text = PG_END.sub("", text)
    text = re.sub(r"[ \t]+", " ", text)
    # djvu OCR scans carry the odd line of plate noise ("Z/yyyy//yy/.", "^ ^").
    # Drop only lines that are short and mostly not words.
    kept = []
    for line in text.split("\n"):
        s = line.strip()
        if 0 < len(s) < 40:
            alnum = sum(ch.isalnum() or ch.isspace() for ch in s)
            if alnum / len(s) < 0.6:
                continue
        kept.append(line)
    return "\n".join(kept)


def main() -> None:
    parts, manifest = [], []
    header = (
        "CARDENIO CORPUS\n"
        "The History of Cardenio (1613, Shakespeare and Fletcher): a reconstruction\n"
        "Sources: Shakespeare's works, the Beaumont and Fletcher canon, Shelton's 1612\n"
        "Don Quixote, and Theobald's Double Falshood (1728).\n"
        "Every line is the source's own; nothing was rewritten. Position markers look\n"
        "like [origin-1859:5700] and give <source>:<line> in that source file.\n"
    )
    parts.append(header)
    for label, sub in SECTIONS:
        parts.append(f"\n\n########## {label} ##########\n")
        files = sorted((CORPUS / sub).glob("*.txt"))
        if not files:
            raise SystemExit(f"No files in corpus/{sub}")
        for p in files:
            text = clean(p.read_text(errors="replace"))
            digest = hashlib.sha256(text.encode()).hexdigest()
            lines = text.split("\n")
            marked = []
            for i, line in enumerate(lines):
                if i % MARK_EVERY == 0:
                    marked.append(f"[{p.stem}:{i + 1}]")
                marked.append(line)
            block = "\n".join(marked)
            parts.append(f"\n\n===== {p.stem} =====\n\n{block}")
            manifest.append({"section": label, "file": f"{sub}/{p.name}", "stem": p.stem,
                             "sha256_16": digest[:16], "chars": len(text),
                             "lines": len(lines), "est_tokens": len(text) // 4})
    doc = "".join(parts)
    colophon = ["", "", "########## COLOPHON ##########",
                "Sources and hashes (sha256[:16]):"]
    for m in manifest:
        colophon.append(f"  {m['file']}  {m['sha256_16']}  {m['chars']:,} chars  ~{m['est_tokens']:,} tokens")
    colophon.append("")
    colophon.append("NOT INCLUDED (an absence claim about this corpus is scoped by this list):")
    colophon += ["  " + line for line in NOT_INCLUDED]
    colophon.append("")
    colophon.append(f"Totals: {len(manifest)} sources, {len(doc):,} chars, ~{len(doc) // 4:,} tokens.")
    doc += "\n".join(colophon) + "\n"
    OUT.write_text(doc)
    MANIFEST.write_text(json.dumps({"sources": manifest, "total_chars": len(doc),
                                   "est_tokens": len(doc) // 4,
                                   "not_included": NOT_INCLUDED}, indent=2))
    print(f"wrote {OUT}  {len(doc):,} chars  ~{len(doc) // 4:,} tokens  {len(manifest)} sources")


if __name__ == "__main__":
    main()
