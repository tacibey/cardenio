# Submission

Deadline: **15 December 2026, 23:59 PT = 16 December 10:59 TSİ**.

| | |
|---|---|
| Repo | https://github.com/tacibey/cardenio (public) |
| Site | https://cardenio.mindtxt.workers.dev |
| Play | `scenes/cardenio-A.md` |
| Report | `REPORT.md` |

## Checklist (official rules)

- [x] Public repo, staying public until the winners are announced
- [x] README says how Savant was used
- [ ] X post: repo link, screenshot, `@subquadratic`, `#BuiltWithSavant`, `#contest`
- [ ] Entry form: name, email, X handle, country, X post link, repo link, team, 18+ confirmation
- [x] One entry (Cardenio only - the Darwin idea was dropped)
- [x] Demo assets: `results/hero.png`, the live site, `scenes/cardenio-A.md`
- [x] Licence (MIT) + credits (`CREDITS.md`)

## X post (final draft)

> We put all of Shakespeare, all of Fletcher, Shelton's 1612 Don Quixote and Theobald's
> Double Falshood - 3.3 million tokens - into ONE request and asked SubQ Savant to
> reconstruct the lost Cardenio (1613). Then we ran the tests scholars use on Henry VIII.
>
> Mean Delta to the nearer author: memory in mind 0.98, retrieval 1.11, persona alone
> 1.09. The arm that held the whole corpus wrote closest to the authors - and never
> copied a phrase (retrieval: 2.5% near-copy).
>
> The hand labels are tested, not trusted: scene by scene the test cannot settle them,
> and we say so.
>
> A reconstruction, not Shakespeare's text. @subquadratic #BuiltWithSavant #contest
>
> Repo: https://github.com/tacibey/cardenio
> Site: https://cardenio.mindtxt.workers.dev

Thread continuation:
1. The corpus: what went in, what did not (`harness/build_corpus.py`, colophon), and the
   coverage check.
2. The honest cost: 3.3M tokens prefill in 2 minutes, but at `high` reasoning the model
   did not return for an hour; every comparison run is at `low`, and the report says so.
3. The calibration: Henry VIII and Two Noble Kinsmen held out; 86.9% of Shakespeare
   scenes called Shakespeare, 83.7% of Fletcher windows called Fletcher, 43% of the
   co-written scenes called Fletcher.
4. What failed: per-scene S/F attribution is noise; the Fletcher reference is a mixed canon.

## Form: short description

Cardenio: a stylometrically audited AI reconstruction of the lost 1613 play by
Shakespeare and Fletcher. Savant reads all of Shakespeare, all of Fletcher, Shelton's
1612 Don Quixote and Double Falshood in one request, then writes scenes labelled [S] or
[F]. We test them with the function-word and verse tests scholars use on Henry VIII,
against a retrieval arm and a no-corpus arm. Everything is logged, failures included.
A reconstruction, not Shakespeare's text.
