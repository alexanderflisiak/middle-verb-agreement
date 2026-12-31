# Results: V3 tense and words (2026-12-29)

Rules fixed before the run: PLAN.md (version 2, commit 8ea3ac9 with sentences and scripts).
Numbers: results/*.csv; raw scores: results/raw/. Independent recomputation of all four models:
`../review/tense_words_statistics_2026-12-29/` (all values and verdicts agree).

## Order of events (deviation)
The first run of Qwen 3B was stopped by the 2-hour limit of the background job after 5,000 of
18,000 rows. **The analysis of the other three models was done and reported before Qwen 3B was
finished.** It was then completed from the saved shards with unchanged run.py and sentences.
analyze.py and mixed.R had been changed to skip a missing model; with all four present they apply
the plan as written, and the values of the first three models did not change.

## Primary: D on main-study words, long cells, V3 present
| Model | V3 present [95 %] | V3 past (main study) | Verdict |
| --- | --- | --- | --- |
| gpt2 | 15.6 [12.5, 18.7] | 17.4 | effect |
| pythia-410m | 30.1 [27.2, 33.0] | 30.7 | effect |
| Qwen2.5-1.5B | 16.9 [12.7, 21.1] | 19.8 | effect |
| Qwen2.5-3B | 49.3 [45.3, 53.3] | 48.7 | effect |

**The second level also costs with a present-tense V3** (4 of 4; the mixed model agrees, three of
the four fits are singular). Qwen 3B missed the copula gate of the main study (49.9 against 50);
this plan has no gate.

## Descriptive: tense and words (short cells)
D = phrase control minus object relative, points; next-position scoring (Gray's words: 1,094
families with single-token V2) and, in brackets, aligned scoring (all families).

| Model | Gray, present | Gray, past | Main, present | Main, past | Tense part | Word part |
| --- | --- | --- | --- | --- | --- | --- |
| gpt2 | -2 (-1) | 5 (6) | 11 (11) | 16 (14) | 6 (5) | 12 (10) |
| pythia-410m | 17 (13) | 18 (12) | 20 (22) | 27 (29) | 4 (3) | 5 (13) |
| Qwen2.5-1.5B | 9 (14) | 11 (11) | 24 (23) | 32 (20) | 5 (-3) | 18 (8) |
| Qwen2.5-3B | 18 (22) | 15 (17) | 38 (40) | 38 (35) | -2 (-5) | 22 (18) |

- **What is decomposed is not the observed pretest to main-study gap.** It is short cells against
  short cells (18, 9, 23, 20 points). The main study's D comes from long cells; long-cell D minus
  the pretest value is 10, 19, 5 and 33.
- Tense moves D by -5 to 6 points.
- The word part is larger than the tense part in all eight point estimates, but the 95 % interval
  of the difference excludes 0 only for Qwen 1.5B and Qwen 3B. For GPT-2 and Pythia the order is
  not established.
- The single-token filter moves the baseline by itself. Pretest E minus B on all families is 6.9,
  11.7, 14.5, 16.1; on the 1,094 families kept here (same pretest scores) -0.2, 18.4, 8.7, 16.9.
  In the next-position scoring the word part therefore includes this filter.
- The two scorings differ by up to 12 points in the table cells and by 18 for the Qwen 1.5B gap.
  The interaction tense x words excludes 0 for Pythia (6 to 8).
- This compares two particular word lists and says nothing about lexicons in general.

## Exploratory: the number of N3
Long cells, main words, next-position scoring; D when N3 matches N2 against when it does not:

| Model | V3 past | V3 present |
| --- | --- | --- |
| gpt2 | 17 against 18 | 11 against 20 |
| pythia-410m | 25 against 36 | 21 against 39 |
| Qwen2.5-1.5B | 8 against 31 | -0 against 34 |
| Qwen2.5-3B | 38 against 59 | 30 against 69 |

With long cells, D is smaller when N3 matches N2, already with past-tense V3 in Pythia and both
Qwen models, and more so with present tense (present minus past of the difference excludes 0 in
all four models and both scorings, -6 to -30). In the short cells Pythia partly runs the other way.
Within one half, the numbers of N2 and N3 are tied, so these values are not pure N2 effects: they
show that the pull of N3 differs between the two sentence types. Intervals for the split come from
the review script (rec.py, run with Qwen 3B added), not from analyze.py.

## Checks
- The cells that exist in the main study reproduce its values (e.g. gpt2 short cells 50.9 and 35.3).
- Aligned scoring of Gray's present-tense cells is close to the pretest's aligned E minus B
  (GPT-2 -1 against -2, Pythia 13 against 14, Qwen 1.5B 14 against 14, Qwen 3B 22 against 22).
