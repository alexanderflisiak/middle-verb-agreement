# Plan for the main study: what produces the failure at the middle verb?

Version 3 of 2026-12-28. Version 2 (after an independent critic and an independent statistical
review) was approved by the author. Version 3 changes the interval method and reports the precision
simulation, both before any model saw the material. No model run on this material yet. Runs need the author's approval.
All thresholds are our own proposal, not taken from the literature.

## Question
In doubly center-embedded sentences, language models barely let the number of the middle
subject (N2) determine the middle verb (V2). How much of this is due to (P) missing relative
pronouns, (D) embedding depth, and (A) material between N2 and V2, here an adverbial before V2?

The exploratory pretest (pretest/, review/pretest_statistics_2026-12-28/ on their branches)
found +30 to +35 points for "that" and 7 to 14 points for depth 2 against a phrase of similar
length (below its threshold of 20). There, depth was mixed with the word directly before V2
(a noun in the control, the verb V3 in the depth-2 sentence). This study is confirmatory:
new words, new sentences, rules fixed before the first run.

## Design
2000 sentence families, 250 per number pattern of N1, N2, N3.

Factors at V2 (2 x 2 x 2):

| | short | long (adverbial before V2) |
| --- | --- | --- |
| depth 1 + phrase | The N1 (that) the N2 near the N3 V2 | The N1 (that) the N2 near the N3 ADV V2 |
| depth 2 | The N1 (that) the N2 (that) the N3 V3past V2 | The N1 (that) the N2 (that) the N3 V3past ADV V2 |

- P: all relative pronouns present or all absent.
- D: a second relative clause against a prepositional phrase with the same third noun.
  In the long cells the words directly before V2 are identical at both depths.
- A: ADV is a noun-free, number-neutral adverbial of three or more words ("almost certainly
  still", "quite probably also", "very likely still", "more often than not"), rotated over
  families and the same in all cells of a family.
- V3 is past tense, so it carries no number cue.

Additional V2 cells:
- subject-relative control, long, with "that": The N1 that the N2 that V3past the N3 ADV V2
  (a second clause and verb, but no third open subject);
- no third noun: The N1 (that) the N2 (ADV) V2 (4 cells, baseline);
- only the outer or only the inner "that", depth 2, long (2 cells).

Check cells:
- V3 position, depth 2, with and without "that" (present-tense V3 forms as choices);
- copula (is/are), both depths, with and without "that", long.

21 cells x 2000 = 42,000 prompts per model. The adverbial also announces a verb, so A is read as
"adverbial before V2", not as a word count; it also removes the noun directly before V2.

## Words
About 200 person nouns (not scored, so no single-token limit) and about 60 transitive verbs, used
as V2 or V3 (never both in one sentence); none from Gray's lexicon.
Both present forms of every scored verb are a single token in all models, so both choices are
compared at one position and the multi-token scoring problem of the pretest cannot occur.
Tokenizer check (2026-12-28, tokenizer files only): 75 of 99 candidate verbs qualify.
Verb sampling and adverbials are generated with a fixed seed; the sentence file is committed
before any run.

## Measures
Controller effect (as in the pretest): share of plural choices with a plural N2 minus that with
a singular N2, number patterns weighted equally, ties excluded. 0 = N2 is ignored, 100 = always
followed. Effects of N1 and N3 are reported alongside (descriptive).
Intervals (stats.py): multiway cluster-robust variance on family-level influence values, adding
the cross products of families that share a noun (any position) or a verb (as V2 or V3, one list); t distribution with
61 degrees of freedom. Changed from version 2, which named a bootstrap with product weights over
families, nouns and verbs: in a simulation of this design that bootstrap gives a standard error
of 16 points where the true one is 4.0 (power_bootstrap.py), because the noise of the 2000
families is inflated by every resampled factor.
Sensitivity: mixed model on the log-probability difference with random intercepts for family,
nouns and verbs and random slopes of the contrasts by noun and verb.

## Primary contrasts (per model, at V2)
1. P: with minus without "that", mean of the four depth x adverbial cells.
2. D: object relative minus phrase, with "that", long cells (same preceding words).
3. A: long minus short, with "that", mean over the two depths. Also reported without N3.
4. P x D: effect of "that" at depth 2 minus at depth 1, long cells.

Secondary, fixed now but not part of the main claim: object relative minus subject relative (the
third open subject); D without "that"; outer against inner "that".

## Decision rules
Per model and contrast, checked in this order:
- **effect**: absolute estimate at least 10 points, 95 % interval excluding 0, and the mixed model
  has the same sign with its interval excluding 0;
- **no effect of 15 points or more**: 90 % interval entirely within -15 to +15, and at least one
  of the compared cells reaches +20 (otherwise both are at the floor);
- **open**: anything else.

The 10 and 15 points are our proposal (15 is about half the "that" effect of the pretest). A true
effect near 10 points will mostly end as "open". No multiplicity correction is applied, given the
10-point floor.

Gates per model: controller effect at least +50 (a) at the copula in the two long cells with
"that" (phrase and object relative), (b) at V2 in the baseline without N3, long, with "that".
For D and P x D additionally at V3 with "that". Cells without "that" are outcomes, not gates.
A statement across models needs at least four passing models and at least two thirds of them
meeting the rule; for an effect, those with the same sign, and no passing model with an effect of
the opposite sign (clarified after the code review, before any run); with fewer than four passing there is no such statement. The
models share the sentences and are not independent replications. All models are reported.
Everything not listed above is exploratory and labelled so.

## Precision
power.py (seed 1, 2000 runs per row, results/power.csv), for one paired contrast with word effects
at or above the largest values seen in the pretest:

| true effect | standard error | "effect" | "no effect of 15 or more" | open |
| --- | --- | --- | --- | --- |
| 0 | 3.7 | 1 % | 97 % | 2 % |
| 10 | 3.7 | 49 % | 38 % | 13 % |
| 15 | 3.7 | 90 % | 6 % | 4 % |

The simulation lets a verb act alike as V2 and V3 (correlation 0.8). The 95 % intervals cover in
92 to 94 % of runs. With word effects twice as large the standard error is 6.3, and a true 15 is
found in 61 %. A true effect of 10 is often labelled "no effect of 15 or more", which is what that
label says and no more.

## Models and compute (4 CPU cores, 15 GB RAM, no GPU)
Base models only, weights pinned to the revision hashes in models.py, downloaded with curl
(fetch.py).

| Model | Parameters | Estimated time |
| --- | --- | --- |
| gpt2 | 0.1 B | 5 min |
| EleutherAI/pythia-410m | 0.4 B | 10 min |
| allenai/OLMo-2-0425-1B | 1.5 B | 20 min |
| Qwen/Qwen2.5-1.5B | 1.5 B | 20 min |
| openai-community/gpt2-xl | 1.6 B | 25 min |
| EleutherAI/pythia-2.8b | 2.9 B | 60 min |
| HuggingFaceTB/SmolLM3-3B | 3.1 B | 60 min |
| Qwen/Qwen2.5-3B | 3.1 B | 60 min |

About 4 to 5 hours in total. Times are estimated from the pretest's progress (bfloat16) and are
not benchmarks. Implementation: a prompt that starts a longer prompt of the same family is read off that longer
pass (same scores up to rounding, checked). All weights in float32 with batch size 8 (the pretest showed that bfloat16 scores
on this CPU change with batch size). Before any scoring, memory is checked for the 3 B models
(about 12 GB); if they do not fit, they run in bfloat16 with batch size 1, fixed at that point.
float32 and small batches may be slower than the estimate.
Not possible here: 7 B and larger (about 15 GB for the weights alone in bfloat16). Llama models
additionally need an access approval on Hugging Face. The author's computer was not checked.

## Order of work after approval
1. Build lexicon and sentences (seed), analysis script tested on simulated scores, power
   simulation. Done: lexicon.py (200 nouns, 62 verbs), generate.py, data/sentences.csv.gz,
   check_tokens.py (all scored forms single tokens in all eight tokenizers).
2. Independent check of both, commit, then run.
3. Independent recomputation from the raw scores.

## Limits
English, one sentence frame, person nouns, random word pairings (some sentences are odd).
"that" also adds words, so P is not free of length. D adds a clause, a verb, a third subject and a
third open dependency at once; the subject-relative control separates only the last two from the
rest. With past-tense V3 the values are not comparable with the pretest or Gray, and without
"that" the string can also be read as a reduced relative. Nothing follows about models of 7 B or
more, where Gray's largest drops are. No human data and no claim about human processing.

## Related work to cite
Length and depth were separated before for RNNs trained on an artificial grammar: Lakretz et al.
2021, arXiv:2101.02258 (abstract read, checked on arXiv; Semantic Scholar was rate-limited).
The critic found no equivalent study with pretrained language models (two web searches, not
exhaustive).
