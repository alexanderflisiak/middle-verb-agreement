# Main study results (2026-12-29)

Rules fixed before the run: PLAN.md (version 3). Numbers: results/*.csv; raw scores: results/raw/.
Independently recomputed: ../review/mainstudy_results_statistics_2026-12-29/ (cells, the 32
primary estimates and intervals, verdicts, gates and the four statements across models agree; the
statements stay the same without SmolLM3, with Qwen 3B added, or with all eight models).

## Decision
Six of eight models pass the gates. OLMo-2-1B and Qwen2.5-3B fail at the copula after the object
relative with "that" (41 and just under 50).

| Contrast (at the middle verb) | Statement | Range over the 6 passing models |
| --- | --- | --- |
| P: "that" against none | positive effect | +14 to +26 |
| D: object relative against phrase, both with "that" | negative effect | -17 to -38 |
| A: adverbial before V2 | no effect of 15 or more | -6 to +9 |
| P x D: does "that" help more at depth 2 | open | -19 to +15 |

The two models that fail the gate show D in the same direction (-26, -49). OLMo-2-1B has no
positive "that" effect (-5).

## Controller effect at V2, long cells, with "that" (0 = subject ignored, 100 = always followed)

| Model | phrase | subject relative | object relative (depth 2) |
| --- | --- | --- | --- |
| gpt2 | 50 | 41 | 32 |
| gpt2-xl | 49 | 52 | 20 |
| pythia-410m | 55 | 39 | 24 |
| pythia-2.8b | 58 | 48 | 20 |
| Qwen2.5-1.5B | 41 | 45 | 21 |
| SmolLM3-3B | 48 | 38 | 14 |

On A the mixed model disagrees in sign with the point estimate in four of the six passing models
(mixed model positive with an interval excluding 0, estimates in points -6 to 0). The rules require
agreement only for an "effect", so the statement stands, but read A with this in mind.

## Secondary (fixed beforehand, not part of the main claim)
- The object relative is 8 to 32 points below the subject-relative control. The two sentences
  also differ in word order, gap position and the word before the adverbial (verb against the noun
  N3), so this does not show how much of D is due to the third open subject.
- Without "that" the object relative is near zero in all six (2 to 15), so D without "that" is
  compressed by the floor.
- Outer "that" alone (2 to 12) is below inner "that" alone (14 to 41) in all six.

## Deviations
- Scoring: nested prompts read off one pass (same values up to rounding, checked before the run).
- The run of the three largest models was interrupted once by lack of memory (two 3B models held at
  the same time); it was restarted with one model per process. No scores were affected.

## Limits
See PLAN.md. In addition: the values are not comparable with the pretest (new words, past-tense V3,
adverbial cells). The mixed-model condition is a weak check: 20 of 32 fits are singular (some word
variances estimated as 0) and N1 and N3 have no random slopes.
