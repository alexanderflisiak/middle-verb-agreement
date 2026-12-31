# Pretest results (2026-12-28)

Rules fixed beforehand in PLAN.md (commit 0cc4e8a). Numbers: results/*.csv; raw scores: results/raw/.

## Decision
- **Does the sentence form matter? Yes, in 4 of 4 models.**
- **Is there a problem with the second level of at least +20? No, in 0 of 4 models.**
- All four models pass the gate, and V3 in B is at least +50 in all four.

Controller effect at V2 (percentage points; +100 = error-free agreement):

| Model | A: bare | B: "that" | E: one level, distance | B minus A [95 % CI] | E minus B [95 % CI] |
| --- | --- | --- | --- | --- | --- |
| gpt2 | 9 | 44 | 51 | 35 [32, 39] | 7 [3, 11] |
| pythia410 | -4 | 27 | 39 | 31 [26, 35] | 12 [7, 16] |
| qwen1.5b | -3 | 31 | 45 | 34 [30, 38] | 15 [11, 18] |
| qwen3b | 2 | 26 | 42 | 24 [20, 28] | 16 [12, 20] |

E minus B is above 0 in all models: there is a smaller cost of the second level, below the
threshold. Even in B and E agreement is far from the single-embedding control D (79 to 90).

N1 effect, B minus A: -16 (gpt2), +26, +1, +16. No consistent direction.

## Replication check of condition A: not met as fixed
Cells (model x checkpoint x number pattern) over the 2-point tolerance: gpt2 1 of 24,
pythia410 7 of 24 (max 4.2), qwen1.5b 0, qwen3b 0. Item agreement with Gray's released
scores: 96.7, 95.8, 98.9, 99.0 %. Search for the error: Gray's unchanged script on the same
CPU agrees with the released scores about as well (96.8 % gpt2, 95.5 % pythia410, partial
runs). The likely cause is bfloat16 rounding on CPU (released scores: GPU). The tolerance
was not changed.

## Deviations
- Batch size 16 for gpt2 (all) and pythia410 A to C, then 64 (speed).
- Qwen 3B was finished in several runs after a time limit; scores are cached per 1000 items.

## Limits
- Verbs with several tokens: the span rule inherited from Gray's script compares different
  words in part of the V2/V3 items. Post hoc checks by the independent statistician (not
  part of the fixed analysis), see review/pretest_statistics_2026-12-28/: same two decisions
  for all four models (no difference in the main values); with aligned scoring qwen3b alone
  passes E minus B (1 of 4, decision unchanged); the gpt2 N1 difference changes sign.
- E minus B mixes depth with the verb V3 (or noun N3) directly before V2.
- The family bootstrap holds only for this lexicon (20 nouns, 15 verbs).
- The missing-verb measure is uninformative: P(is/are) is near 1 of the sum in all conditions,
  also in D.
- With/without "that" at depth 1 is known work; see lit/literature.md.
