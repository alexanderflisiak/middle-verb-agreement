# Pretest plan: agreement with and without "that"

Fixed on 2026-12-28, before any model run. Approved by the author on 2026-12-28.
Thresholds are our own proposal, not taken from the literature.

## Question
Do language models fail at the middle verb because of the second level of
embedding, or because of the bare relative clauses in Gray's (2026) sentences?

## Material
The 2000 sentence families of CE-Agree v0.7_nf2000 (Gray, CC BY 4.0), same words
in all conditions.

| Cond. | Template | Checkpoints |
| --- | --- | --- |
| A | The N1 the N2 the N3 V3 V2 is late | V3, V2, COPULA (Gray's items, unchanged) |
| B | The N1 that the N2 that the N3 V3 V2 is late | V3, V2, COPULA |
| C | The N1 the N2 V2 is late | V2, COPULA |
| D | The N1 that the N2 V2 is late | V2, COPULA |
| E | The N1 that the N2 near the N3 V2 is late | V2, COPULA |

## Models
gpt2 (607a30d783df), EleutherAI/pythia-410m (9879c9b5f8be), Qwen/Qwen2.5-1.5B
(8faed761d45a), Qwen/Qwen2.5-3B (3aab1f1954e9), weights in bfloat16, CPU,
torch 2.5.1, transformers 4.57.3.

## Scoring
As in Gray's score_minpairs.py: log probability of the first contiguous token
span in which the two continuations differ. Main analysis: log-softmax in
float32 (Gray's corrected script). The replication check uses log-softmax in
bfloat16, which produced Gray's released scores.

## Measures
Controller effect: share of plural choices with a plural controller minus that
share with a singular controller, weighted equally over all number patterns of
the nouns present. Exact ties are excluded. The effect of any other noun is
computed the same way. 95 % intervals: bootstrap over sentence families,
10,000 resamples, seed 1, percentile.

Pre-specified quantities:
1. Controller effect at V2: gain B minus A, and difference E minus B.
2. Effect of N1 at V2, A against B (Gray's main finding).

Descriptive only: effects of the other nouns, and the missing middle verb:
P(is) + P(are) divided by that sum plus P(both V2 forms) (full word forms) at
the V2 position, for A and B against D.

## Decision rules
Gate per model: controller effect at COPULA at least +50 in C and in D. Only
models above the gate count. A rule holds if it is met by a majority of those
models and by at least two. With fewer than two, the pretest is uninterpretable.

| Question | Yes if | Interpretable only if |
| --- | --- | --- |
| Does the sentence form matter? | B minus A at least +20, interval above 0 | gate met |
| Is there a problem with the second level? | E minus B at least +20, interval above 0 | controller effect at V3 in B at least +50 |

For question 2 the majority is taken over the models that pass the gate and the
V3 condition (at least two). Two times "no": the topic is not pursued.

## Replication check (condition A)
Per model, checkpoint and number pattern, accuracy (ties counted wrong, as in
Gray) differs by at most 2 points from the released item scores. Otherwise the
error is searched first.

## Not blind
Gray's values for A are known (controller effect -6 to +10), and we saw +22 to
+45 in Zhang et al.'s data with "that" and other sentences (GPT-2, Llama 3,
OLMo 2).

## Limits
One template, English, four small to medium models. No comparison with humans or
with the assembly model.
