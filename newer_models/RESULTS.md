# Added run on newer models (2026-12-29)

Rules fixed before the run: PLAN.md. **The run itself was decided after the main study.** Numbers:
results/*.csv; raw scores: results/raw/ (Gemma without `<bos>`: results/raw_nobos/).
Independently recomputed from the raw scores, without model runs:
../review/newer_models_statistics_2026-12-29/ (all numbers agree; check_stack.py and the token
statements were not checked).

## Gates
Olmicro 2.7B and Gemma 4 E2B pass. Qwen3.5-2B fails at the copula after the object relative with
"that" (41.8, needed 50), so it does not count; its values are shown.

## Against the main study's statements (the two passing models)
| Contrast (at the middle verb) | Main study, six models | Olmicro | Gemma 4 | Qwen3.5 (fails gate) | Result by the rule of PLAN.md |
| --- | --- | --- | --- | --- | --- |
| P: "that" against none | +14 to +26 | +20.7 | +11.1 | +19.9 | holds |
| D: object relative against phrase | -17 to -38 | -39.0 | **-6.0** (no effect of 15 or more) | -46.1 | **not settled** |
| A: adverbial before V2 | no effect of 15 or more | +8.6 | -3.2 | -5.1 | holds |
| P x D | open | -6.7 (no effect of 15 or more) | +18.0 (effect) | -4.6 | nothing to repeat |

## Controller effect at V2, long cells, with "that" (0 = subject ignored, 100 = always followed)
| Model | no third noun | phrase | subject relative | object relative |
| --- | --- | --- | --- | --- |
| Olmicro 2.7B | 97.8 | 58.7 | 55.8 | 19.7 |
| Gemma 4 E2B | 91.1 | 27.5 | 36.7 | 21.5 |
| Qwen3.5-2B (fails gate) | 91.6 | 57.2 | 39.7 | 11.1 |

With the object relative the two passing models stay in or near the range of the six earlier ones
(14 to 32). Gemma's small D comes from its phrase cell, which is far below the earlier models
(41 to 58): with a third noun inside a phrase, Gemma already follows the first noun rather than the
subject (controller effect 70 against 28; the third noun has 11).

## Secondary comparisons (fixed for this run)
| Comparison | Olmicro | Gemma 4 | Qwen3.5 (fails gate) |
| --- | --- | --- | --- |
| third noun: phrase minus no third noun | -39.1 | -63.6 | -34.4 |
| subject relative minus phrase | -2.9 | +9.2 | -17.5 |
| first noun minus own subject, object relative | +52.6 (72 against 20) | +42.2 (64 against 22) | +58.2 (69 against 11) |

The third-noun loss and the first-noun effect differ by at least 10 points in all three. Subject
relative minus phrase does not in the two passing models.

## Mixed model
Same sign as the estimate with an interval excluding 0 for every "effect" verdict. On A it has the
opposite sign for Gemma and Qwen3.5 (as in four of six models of the main study).

## Gemma without `<bos>` (sensitivity)
Without `<bos>` the model mostly ignores the nouns (every long V2 cell with "that" about 0 to 1,
gates failed). The plan's choice of the tokenizer's default therefore matters for Gemma.

## Checks and deviations
- GPT-2 rescored in the new software on 100 families: log probabilities differ by at most 5.3e-05,
  0 of 2100 choices change (check_stack.py).
- No deviation from PLAN.md.

## Limits
See PLAN.md. Two passing models; "holds" means these two, not newer models in general. Gemma and
Olmicro differ in architecture, data and training at once.
