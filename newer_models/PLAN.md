# Added run: do the main study's results hold in newer models?

Fixed on 2026-12-29, before any of the three models saw a sentence of the material.

## Why, and what was known when this was decided
This run was **decided after** the main study (../mainstudy/RESULTS.md), the follow-up on tense
(../tense_words/) and two reviews of the draft. The author asked how old the models were and approved
the run on 2026-12-29. It is therefore an addition after the fact: in the paper it is labelled
so, and it changes none of the statements of the main study. It is reported whatever comes out.
So far the three models have only been loaded and run on a few made-up sentences that are not
part of the material (to test loading, memory, speed and batching), and their tokenizers have
been applied to the sentences.

## Models
Base (pretrained, not instruction-tuned) models, one per family, revisions in models.py.

| Name | Model | Released | Loaded parameters | Architecture |
| --- | --- | --- | --- | --- |
| olmicro | allenai/olmicro-2.7b-base | 2026-11-30 (blog) | 2.69 B | 30 layers: 24 Gated DeltaNet (recurrent linear attention), 6 full attention, no positional encoding |
| qwen3.5 | Qwen/Qwen3.5-2B-Base | 2026-03-02 (small models) | 1.88 B (text model) | 24 layers: 18 Gated DeltaNet, 6 gated attention; multimodal checkpoint, vision part not loaded |
| gemma4 | google/gemma-4-E2B | 2026-04-02 (family) | 4.63 B, of which about 2.35 B are per-layer embedding tables ("2.3B effective") | 35 layers of attention (sliding window and global), not recurrent; multimodal checkpoint, vision and audio not loaded |

Sources: model cards at the pinned revisions; https://allenai.org/blog/olmicro;
https://www.marktechpost.com/2026/03/02/alibaba-just-released-qwen-3-5-small-models-a-family-of-0-8b-to-9b-parameters-built-for-on-device-applications/
(press report; the card's own citation says February 2026);
https://blog.google/innovation-and-ai/technology/developers-tools/gemma-4/.
The Qwen card calls the weights pre-trained only, and its overview also lists "Pre-training &
Post-training". Olmicro's base model includes mid-training and a long-context stage. With prompts
under 20 tokens Gemma's sliding window never cuts anything off.
The choice of these three is not a sample of recent models. Larger ones do not fit this machine.

Models of the main study, for comparison of age: GPT-2 2019-02-14 and GPT-2 XL 2019-11-05
(https://en.wikipedia.org/wiki/GPT-2); Pythia, arXiv:2304.01373 submitted 2023-04-03;
Qwen2.5 2024-09-19 (https://qwenlm.github.io/blog/qwen2.5/); OLMo 2 1B 2025-05-01
(https://docs.allenai.org/release_notes/olmo-release-notes); SmolLM3 2025-07-08
(https://huggingface.co/blog/smollm3).

## Unchanged from ../mainstudy/PLAN.md
Sentences (data/sentences.csv.gz, all 21 cells, 2000 families), measure (controller effect),
intervals (stats.py), mixed model (mixed.R), the four primary contrasts and their direction,
decision rules (10 and 15 points), gates (+50), float32, batch size 8, both verb forms read at one
position. The scoring and analysis functions are imported from ../mainstudy/, not copied.

## Tokens
All 126 forms of the lexicon (every verb form that can be scored, and is/are) are a single token
after a space in all three tokenizers, and a prompt's tokens followed by the word's token equal
the tokens of prompt plus word (checked on 3000 prompts). Had a form needed more than one token,
the rule would have been: drop that verb's families for that model only and report the number.
It does not apply.

## What differs, fixed now
- **Beginning of the prompt.** The tokenizer's default is used. It adds nothing for the eight
  earlier models, Olmicro and Qwen3.5, and adds <bos> for Gemma 4, which is how Gemma is meant to
  be fed. Gemma is also run without <bos>; that run is a sensitivity check and decides nothing.
- **Precision for Gemma.** The model does not fit in float32 as a whole. The per-layer embedding
  table stays in bfloat16, its stored type, and looked-up rows are converted to float32. This is
  exact (load.py). All other weights are float32.
- **Software.** Python 3.13, torch 2.11.0, transformers 5.15.1 (main study: 3.12, 2.5.1, 4.57.3),
  needed for the new architectures. Olmicro runs with the model code shipped in its repository at
  the pinned revision, on the slow PyTorch path for the recurrent layers. check_stack.py rescores
  100 families with GPT-2 in the new environment and reports how far the values move.
- **Checks done on made-up sentences:** a prompt gives the same values alone, in a padded batch
  and as the start of a longer prompt (differences at most 1.2e-05 in log probability).

## Judging
Per model and primary contrast, the main study's verdict. The main study's rule for a statement
across models needs four passing models, so three new ones give no statement of their own.
Instead, for P (positive), D (negative) and A (no effect of 15 or more), over the new models that
pass the gates:
- **holds**: at least two pass and every one of them has the main study's verdict and sign;
- **contradicted by at least one model**: a passing model shows an "effect" of the opposite sign
  (for A: an "effect" of either sign);
- **not settled**: anything else.
P x D was "open" in the main study; it is reported per model with nothing to repeat.
A model that fails the gates is reported with its values and does not count.

## Secondary comparisons, fixed for this run
These were exploratory or post hoc for the eight models. For the new models they are named in
advance. Same rule for each: the values differ if the estimate is at least 10 points and the 95 %
interval excludes 0; no mixed model. Cells are long, with "that".
- third noun: V2 with a phrase minus V2 with no third noun (expected negative);
- subject relative minus phrase (the main study's six models: -16 to +4);
- first noun against own subject in the object relative: controller effect of N1 minus that of N2
  (expected positive; needs the V3 gate, like D).

The follow-up with present-tense V3 (../tense_words/) is not repeated.

## Limits
Three models, base models under 3 B, one machine. Nothing follows about larger or instruction-tuned
models. Newer models differ from older ones in data, training length and architecture at once, so
a difference cannot be attributed to any one of them.
