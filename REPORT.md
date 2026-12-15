# Cardenio - report

Every claim here is produced by a script in `harness/` and every run is logged in
`runs/`, failures included.

## 1. What this is

A reconstruction of *The History of Cardenio* (1613), the lost play that Humphrey
Moseley registered in 1653 as "Mr. Fletcher & Shakespeare's", written by SubQ
Savant 1.4 holding the whole relevant corpus in one request - and an experiment
that asks whether that buys anything over retrieval or over a persona alone.

**This is an AI reconstruction. It is not Shakespeare's or Fletcher's text, and
the hand labels are tested, not trusted.**

## 2. The corpus

**3,324,640 prompt tokens in one request** (measured by the API, not estimated):

| Section | Sources | Notes |
|---|---|---|
| Shakespeare | 43 works | Gutenberg text, one file per work; Henry VIII and The Two Noble Kinsmen included on purpose (they are the calibration) |
| Beaumont and Fletcher canon | Cambridge edition, ed. A. R. Waller, 10 vols | Gutenberg #10620, #12040, #39249, #50031, #45780, #45781, #47156, #35303, #47240, #50096 |
| Cervantes, trans. Shelton (1612) | Don Quixote Part I, the Cardenio span | Internet Archive; the slice is recorded in `harness/slice_shelton.py` |
| Theobald, Double Falshood (1728) | first edition | Internet Archive scan, OCR |

`harness/build_corpus.py`: deterministic, manifest with sha256 per source,
position markers every 100 lines (`[shelton_dq_vol1:9600]`), colophon that states
what is **not** included (Arden 2010, Taylor, RSC, the Spanish original, Drood) so
every absence claim has a scope. `harness/verify_corpus.py`: 57 sources, 10 random
400-character samples each, **no source missing a sample**.

## 3. Latency: the constraint that shaped everything

| Run | Prompt tokens | Effort | Result |
|---|---:|---|---|
| Probe, one-word answer | 3,324,640 | low | **123.8 s**, 0 reasoning tokens |
| Plan task, arm A | 3,324,640 | high | **no answer in 60 min** (twice) |
| Plan task, arm A | 3,324,640 | medium | **no answer in 120 min** |
| Plan task, arm A | 3,324,640 | low | **192 s** (3,325,056 tokens from cache) |
| Plan task, arm B | 46,291 | low | 5 min total, 4 search rounds |
| Plan task, arm C | 1,324 | low | 182 s (8,669 reasoning tokens) |
| Scenes, arm A (10 calls) | 3,325,824 cached each | low | 52-118 s per scene |
| Scenes, arm B (10 calls) | 25k-78k each | low | 144-281 s per scene |

Prefill is not the problem: 3.3M tokens take about two minutes. **Reasoning over a
huge context is.** At `high` and `medium` the model reasoned for hours without
returning; every arm was therefore run at `low` for the comparison, and the
artefact scenes likewise. This is a deviation from the plan's `max` and it is
stated here rather than hidden. The prefix cache works: repeated requests over the
same corpus came back almost entirely from cache.

## 4. The test is calibrated before it judges (G1)

Henry VIII, The Two Noble Kinsmen and Pericles are left out of both reference
sets, then classified scene by scene (function words, Burrows' Delta,
nearest centroid). `results/g1-calibration.json`.

| Measure | Result |
|---|---|
| Held-out Shakespeare scenes called Shakespeare (leave-one-play-out) | **86.9%** (542/624) |
| Held-out Fletcher windows called Fletcher | **83.7%** (144/172) |
| Co-written plays: scenes called Fletcher | **43%** of 65 |

The test does not call everything Shakespeare, and it finds the co-written plays
mixed, as the scholarship holds them to be.

## 5. The plans (A / B / C, same task, same effort)

`plans/a-plan.md`, `plans/b-plan-low.md`, `plans/c-plan-low.md`;
`results/plan-audit.json`.

| | A (memory in mind) | B (memory by search) | C (persona only) |
|---|---|---|---|
| scenes | 10 | 13 | 12 |
| acts | 2/2/2/2/2 | 4/3/2/2/2 | 3/3/3/2/1 |
| [S+F] seams | 1 | 3 | 5 |
| Fletcher share | 0.40 | 0.38 | 0.33 |
| words outside the tables | 1,059 | 1,237 | 918 |

A produced the only evenly distributed map, and one seam per act at most. B, after
four search rounds, wrote: *"The memory has returned the same passages four
times; nothing new is left in it."* C produced a well-formed map with no
memory at all - which is the point of the costume: it can imitate the shape of
knowledge (it cites Don Quixote I.36, the inn, correctly from training) without
ever having the book in the room.

## 6. The scenes: does the memory help the writing?

Same frozen map, same kernel, same task, ten scenes per arm. Each scene cut to its
first 500 words before measuring, so length cannot explain the result.
`results/scene-scores-{A,B,C}.csv`.

| arm | mean Delta to nearest author | near-copy share | words per scene |
|---|---:|---:|---:|
| **A - memory in mind** | **0.981** | **0%** | 744 |
| B - memory by search | 1.114 | 2.5% | 649 |
| C - persona only | 1.085 | 0% | 643 |

- **A is nearest the authors** by about 0.10-0.13 Delta, and it is the only arm
  that never lifted a phrase: B's 2.5% near-copy is exactly what retrieval
  produces - the model quotes what the search handed it.
- **B ≈ C.** Retrieval bought no measurable style over a persona prompt; its only
  edge was copying.
- **The revision round moved the metric the other way.** The room revised its own ten scenes
  (brief: cut filler archaism, let the verse run on). Read as literature it is better - the
  broken phrases are gone, the lines enjamb. Measured, it went from 0.981 to **1.014**: still
  nearer than B (1.114) and C (1.085), but worse than its own draft. The literary judgement
  and the metric disagree, and both are reported. The final play is the revised one
  (`scenes/cardenio-A.md`), the draft is kept (`scenes/cardenio-A-draft.md`).
- The hand labels are **not** confirmed at scene level: the S/F gap inside a
  generated scene is about 0.02 Delta, which is noise. The room's labels are its
  judgement, and the test is not sharp enough to settle them per scene. Said
  plainly rather than dressed up.

## 7. The play

`scenes/cardenio-A.md` - ten scenes, 5 acts, **7,700 words**, written by arm A,
scene by scene, each with the whole corpus in context. Map: `plans/final-map.md`.
Site: `deploy/public/index.html`, live at https://cardenio.mindtxt.workers.dev, with the
blind test at `/blind.html` (one real Shakespeare scene, one A scene, one C scene, shuffled,
answers hidden behind `<details>` - no JavaScript).

## 8. What failed, and what is not claimed

- **`high`/`medium` reasoning never returned** on the 3.3M-token context; all runs are `low`. The model reasons a great deal even then.
- **The S/F classifier cannot settle single scenes** of machine-written pastiche; it settles corpora, not scenes.
- The Fletcher reference is a mixed canon (Beaumont, Massinger, and Shakespeare shares in it).
- Double Falshood is an OCR scan; Shelton is present as the Cardenio span only.
- Savant may know Double Falshood from training: the near-copy scan catches copying, not remembered paraphrase.
- One sample per arm and task: a 0.1 Delta difference is reported, but not a confidence interval.
- Nothing here says Shakespeare wrote any line.
