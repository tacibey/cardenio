# Pre-registration v1 - Cardenio

Frozen before any scene was written. Tag: `prereg-v1`. Written 14 December 2026,
for the SubQ Contextmaxxing Competition (deadline 15 December 2026, 23:59 PT).

## The claim

A mind that holds the whole corpus in one context reconstructs the lost *History of
Cardenio* (1613, Shakespeare and Fletcher) more like its authors than the same mind
reading the same corpus through retrieval, or a persona with no corpus at all.

This is a stylometric claim about a *range*, not an attribution: the test can say a
scene sits inside the target author's stylistic range. It cannot say Shakespeare
wrote it, and this project never claims that.

## Design

- **Model:** `subq-savant-1.4` for every arm, same kernel, same task text.
  `reasoning_effort=high` for the pilot, `max` for the final runs;
  `temperature=1`, `top_p=1` (the provider fixes temperature at 1, so repeats vary
  and k=1 is run per arm and task).
- **A - memory in mind:** the whole corpus in one request (cached prefix).
- **B - memory outside:** same kernel, corpus reachable only by search (BM25 over
  the same text, 4 rounds, up to 24 passages of 1,200 characters per round, every
  query and every returned passage logged).
- **C - no memory:** the kernel alone.
- **D (optional, only if time):** the richest persona prompt, no corpus.

## Tasks

1. **T1, the plan:** a scene map - 5 acts, 8-14 scenes, each with a hand ([S]/[F]),
   a Shelton anchor, a Double Falshood counterpart, a cast table.
2. **T2, the scenes:** the frozen map is written, scene by scene, in each arm.
3. **T3, the silence set:** questions the corpus can and cannot answer (does an arm
   refuse what it cannot know, or invent?).

## Metrics

**Held out** (never shown to any arm, used for the final judgement):
- Function-word profile (100 words) and Burrows' Delta to the Shakespeare and the
  Fletcher reference centroids, plus the nearest-centroid verdict.
- Enclitic and contraction profile ('em/them, ye/you, hath/has, doth/does).
- Near-copy scan against the corpus and against Double Falshood (n-gram overlap).

**Feedback metrics** (may be used inside the author's room, so they cannot be
evidence): feminine-ending rate, run-on lines, prose/verse share.

**Plot fidelity:** how many Shelton beats a scene carries, checked against the
source by hand.

## Hypotheses and what each result means

- **H1:** A's scenes land nearer the target author's centroid than B's or C's.
- **H2:** A does this without lifting long phrases from the corpus (near-copy scan).
- **H3:** A follows the Shelton plot more closely than B.
- **H0:** no difference, or B is equal. H0 will be published with the same care as
  H1, and the write-up will say where long context did *not* help.

## G1 - the test is calibrated before it judges

The classifier is trained on Shakespeare's solo scenes and on windows of the
Beaumont and Fletcher canon, with Henry VIII, The Two Noble Kinsmen and Pericles
left out. Result (`results/g1-calibration.json`): held-out Shakespeare scenes are
called Shakespeare 86.9% of the time, held-out Fletcher windows are called
Fletcher 83.7%, and the two co-written plays come out 43% Fletcher scene by scene -
mixed, as the scholarship holds them to be.

## What will be published

Every run (request and answer), every table, every failed scene, and every metric
that did not support the claim. Thinking output is not published.

## Limits, known now

- Savant may have read Double Falshood in training; a near-copy scan catches
  copying, not remembered paraphrase.
- The Fletcher reference is a mixed canon (Beaumont, Massinger, Shakespeare shares).
- Shelton's Don Quixote is present as the Cardenio span only (see
  `harness/slice_shelton.py`).
- Double Falshood is an OCR scan and carries plate noise.
- One sample per arm: the difference we claim must be large enough to see without a
  confidence interval, or it cannot be claimed.
