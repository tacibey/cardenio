# Cardenio

A stylometrically audited reconstruction of *The History of Cardenio* (1613), the
lost play that Humphrey Moseley registered in 1653 as "Mr. Fletcher &
Shakespeare's", and a controlled experiment on what long context is actually for.

**This is an AI reconstruction. It is not Shakespeare's or Fletcher's text, and it
does not claim to be.**

## The question

Two ways to give a model a library:

- **memory in mind** - the whole corpus in one request (A);
- **memory outside** - the same corpus, reachable only by search (B);
- **no memory** - a persona prompt and nothing else (C).

Same model, same kernel, same task. Which one reconstructs the play more like its
authors - and does it do so for a reason a reader can see?

## The corpus

One request, 3,324,640 tokens (measured): Shakespeare's works; the Beaumont and Fletcher canon
(Cambridge edition, ed. A. R. Waller); Shelton's 1612 *Don Quixote* (the Cardenio
span); Theobald's *Double Falshood* (1728). Built deterministically
(`harness/build_corpus.py`), every source hashed, every 100th line marked with its
origin, and a colophon that states what is *not* included - so every absence claim
has a scope. `harness/verify_corpus.py` checks that every source is present in full.

## How Savant is used

SubQ Savant 1.4 carries the long-context work: in arm A it reads the entire corpus
in a single request (cached prefix, so later requests reuse it); in arm B it is the
same model reading search results over the same corpus; every request and every
answer is logged under `runs/`. The experiment runs through `harness/run_arm.py`
against the SubQ API (`api.subq.ai`).

## What came out of it

| | A: memory in mind | B: memory by search | C: persona only |
|---|---:|---:|---:|
| Mean Delta to the nearer author (scenes, equal length) | **0.98** | 1.11 | 1.09 |
| Near-copy share | **0%** | 2.5% | 0% |

The arm holding the whole corpus wrote closest to the two authors, and it never
lifted a phrase; retrieval's only edge was copying. The hand labels are **not**
confirmed scene by scene - the S/F gap inside a generated scene is noise - and
`REPORT.md` says so plainly.

The play: `scenes/cardenio-A.md` (ten scenes, 7,700 words).
The site: https://cardenio.mindtxt.workers.dev (`deploy/`).

## The test

Attribution is measured, not asserted: function-word profiles, Burrows' Delta to
Shakespeare and Fletcher reference centroids, nearest-centroid verdicts, enclitic
profiles, and a near-copy scan. The test is calibrated first (G1): Henry VIII and
The Two Noble Kinsmen are held out of both references, and the classifier's
verdicts on them are reported. Results, failures included: `REPORT.md`.

## Layout

```
corpus/      sources + the built corpus (manifest, hashes)
kernel/      the author's-room kernel (ALIS)
tasks/       the exact prompts (plan, scenes, silence set)
harness/     build, verify, slice, run, metrics, stylometry, near-copy
runs/        every request and answer
results/     tables and figures
scenes/      the final play, scene by scene
prereg/      what was declared before writing
```

## Licence

Code: MIT. The reconstructed scenes: CC BY 4.0, always labelled as an AI
reconstruction. Source texts remain in the public domain; their modern editions do
not, and none are redistributed here.
