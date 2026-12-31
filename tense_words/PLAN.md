# Plan: does the second-clause cost hold with a present-tense V3, and why was the pretest smaller?

Version 2 of 2026-12-29, after an independent critic (version 1 is in the history).
**Approved by the author on 2026-12-29.** Thresholds are our own proposal.
Clarification before the run: the following word of the aligned scoring is the correct copula of
N1 ("is" or "are"), as in `score_aligned.py`, not always "is". The sentence files and scripts
(generate.py, run.py, analyze.py, mixed.R) were committed before any model saw the material.

## Questions
The cost of the second level D (phrase control minus object relative, at V2) was 7 to 16 points
in the pretest and 16 to 38 in the main study, same four models, no adverbial
(`../review/pretest_vs_mainstudy/`). Words and the tense of V3 changed together.
1. **Primary:** does D on the main-study words hold when V3 is present tense?
2. Descriptive: how does the gap split between tense and words?

## Cells

    object relative:  The N1 that the N2 that the N3 V3 (ADV) V2
    phrase control:   The N1 that the N2 near the N3 (ADV) V2

| Words | Adverbial | V3 present | V3 past | Phrase control |
| --- | --- | --- | --- | --- |
| Main study | with (long) | **new**, primary | exists | exists |
| Main study | without (short) | **new** | exists | exists |
| Gray (pretest families) | without | rescore | **new** | rescore |

Past tense of Gray's verbs is written by hand and listed in the sentence file. A present-tense V3
carries the number of N3.

## Primary rule (as in the main study)
Main-study words, long cells, V3 present, per model: "effect" if D is at least 10 points with a
95 % interval excluding 0 and the mixed model agrees; "no effect of 15 or more" if the 90 %
interval lies within -15 to +15 (and one cell reaches +20); otherwise "open". A statement across
models needs three of the four (the main study asked for four passing of eight).

## Descriptive: the gap on the short cells
- Tense part T = mean over the two lexicons of D(past) - D(present).
- Word part W = mean over the two tenses of D(main) - D(Gray). T + W = the whole gap.
- The interaction tense x words is reported. If it is large, neither part has a fixed share.
- D with present-tense V3 also split by N2 = N3 and N2 different from N3.
- No verdict "tense" or "words", no threshold on the gap. With gaps of 9 to 22 points and errors
  of several points, **an unclear split is the likely outcome.**

## Scoring and intervals
- Main scoring as in the main study: log probability of the two V2 forms at the next position,
  float32, batch 8. On Gray's words this needs one token per form in all four models. The critic
  estimates from Gray's appendix E that about 8 of 15 verbs remain (about 1100 families); the
  count is reported before the run.
- That filter is a third change. So D(Gray, present) is first set against the pretest value, and a
  second calculation scores **all cells and all families** aligned (log probability of the V2 form
  plus the following copula, as in `score_aligned.py`).
- Intervals as in `../mainstudy/stats.py`: families, nouns and verbs. W compares two separate
  family and word sets, so its variances add.

## Models and cost
gpt2, pythia-410m, Qwen2.5-1.5B, Qwen2.5-3B, the pretest revisions. 9 cells x 2000 families with
two continuations each, about 1.5 to 2 hours of compute (estimate from the main study's rate,
not benchmarked) plus downloads.

## Limits
- Two particular word lists, 20 nouns and 15 verbs in Gray's: no statement about lexicons in general.
- Exploratory in origin: designed after seeing both studies. Only the primary rule is fixed ahead
  of the data it uses.

## Consequence for the paper
- Primary "effect": the second-clause result does not depend on past-tense V3.
- Otherwise: the claim is stated for past-tense V3 only.
- The split is reported as it comes, with its interaction.
