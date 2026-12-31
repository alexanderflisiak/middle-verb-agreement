# A Second Object Relative Weakens Subject–Verb Agreement at the Middle Verb in Language Models

Alexander H. Flisiak, independent researcher

[Paper (PDF)](paper.pdf) · [Cite](#citation) · [Reproduce](#reproducing-the-results)

Code, sentences, raw model scores and analysis plans for the paper.

## Abstract

In doubly center-embedded sentences such as The pilot the mechanic the inspectors praise accuses is
late, language models are least accurate at the middle verb (Gray, 2026). Such sentences change
several things at once. We vary relative pronouns, a second relative clause and an adverbial before
the middle verb separately, on 2,000 sentence families with new words and with primary contrasts and
decision rules fixed before the run, in eight base language models of up to 3.1 billion parameters,
six of which pass our checks. We measure how strongly the number of a noun controls the verb, on a
scale from 0 (ignored) to 100 (always followed). In these six models, with relative pronouns and an
adverbial, a second object relative clause lowers the control of the verb's own subject by 17 to 38
points compared with a prepositional phrase that holds the same noun. With this clause the verb
follows the first noun of the sentence (57 to 70) more than its own subject (14 to 32; exploratory).
In log-probability differences the second clause mainly lowers the subject's weight; the first
noun's weight grows clearly in only two of the six models (post hoc). A second subject relative
clause costs less: 9 to 16 points in four of the six models and none in the other two (post hoc).
Relative pronouns raise control by 14 to 26 points. In an added run on three newer models, two of
which pass the checks, the results on pronouns and adverbial held, the cost of the object relative
was not settled (39 and 6 points), and the first noun again outweighed the subject. The material is
one English sentence frame; we have no human data and do not know which mechanism is responsible.

## Main result

Controller effect of the verb's own subject at the middle verb: 0 means its number is ignored, 100
that it is always followed (with relative pronouns and adverbial, 95% intervals).

![Controller effect by structure and model](docs/figure2.png)

Object relative minus phrase control, in points, for the six models that pass the checks:

| Model | Difference [95% interval] |
| --- | --- |
| GPT-2 | −17 [−21, −14] |
| Pythia-410M | −31 [−35, −27] |
| Qwen2.5-1.5B | −20 [−23, −16] |
| GPT-2 XL | −29 [−33, −25] |
| Pythia-2.8B | −38 [−43, −34] |
| SmolLM3-3B | −34 [−38, −30] |

## Repository layout

| Path | Content |
| --- | --- |
| `paper.pdf` | the paper |
| `mainstudy/` | main study: plan, sentence generator and sentences, scoring, raw scores, results |
| `tense_words/` | follow-up on the tense of the inner verb and the word list |
| `newer_models/` | added run on three newer models, decided after the main study |
| `pretest/` | pretest on the sentences of Gray (2026) |
| `analysis/` | tables of the paper, post hoc analyses, check of the ranges stated in the text |
| `figures/` | figure script |

Each study folder has a `PLAN.md`, fixed before its run, and a `RESULTS.md`.

## Reproducing the results

No model runs are needed: the raw scores are included. Tested with Python 3.13 and R 4.3.

```bash
git clone https://github.com/alexanderflisiak/middle-verb-agreement.git
cd middle-verb-agreement
pip install -r requirements.txt
./reproduce.sh
```

`reproduce.sh` rebuilds the tables and reruns the analyses of the main study, the follow-up and the
added run into a temporary folder, then compares them with the committed files. With R and ggplot2
installed it also draws the figures into `figures/`. The mixed-model results (`mixed.csv`, from
`mixed.R`, needs lme4) are read from the committed files. The pretest analysis additionally needs the
item file of Gray (2026); see `pretest/analyze_pretest.py`.

| Paper | Source |
| --- | --- |
| Figure 1 | `figures/fig3_contrasts.pdf` |
| Figure 2 | `figures/fig2_cells.pdf` |
| Figure 3 | `figures/fig6_nouns.pdf` |
| Figure 4 | `figures/fig4_tense.pdf` |
| Figure A1 | `figures/fig5_third_noun.pdf` |
| Tables 2, 3 and A1–A12 | `analysis/tables/`, written by `analysis/make_tables.py` |

`figures/fig1_design.pdf` is drawn by the script but is not part of the paper.

## Rerunning the models

The runs download the models from Hugging Face at the revisions pinned in each `models.py`. The
commands are in [`mainstudy/README.md`](mainstudy/README.md) and at the head of each `run.py`.
Use `requirements-models.txt` (main study, follow-up; Python 3.12) or
`requirements-models-newer.txt` (added run).

| Study | Models |
| --- | --- |
| Main study | GPT-2, GPT-2 XL, Pythia-410M, Pythia-2.8B, OLMo-2-1B, Qwen2.5-1.5B, Qwen2.5-3B, SmolLM3-3B |
| Follow-up and pretest | GPT-2, Pythia-410M, Qwen2.5-1.5B, Qwen2.5-3B |
| Added run | Olmicro 2.7B, Qwen3.5-2B, Gemma 4 E2B |

## Notes on the plans

The plans are as fixed before each run, with two editorial changes: the wording of who approved a
run was shortened, and references to internal files that are not part of this repository were removed
here and in the result notes.

## Third-party material

The pretest and the follow-up contain sentences from CE-Agree (D. M. Gray, CC BY 4.0,
<https://github.com/dmgray2/agreement-interference>). The pretest scoring follows that repository's
`score_minpairs.py` (MIT). The models are not included and keep their own licenses.

## Citation

```bibtex
@misc{flisiak2026agreement,
  author = {Flisiak, Alexander H.},
  title  = {A Second Object Relative Weakens Subject--Verb Agreement at the Middle Verb in Language Models},
  year   = {2026},
  url    = {https://github.com/alexanderflisiak/middle-verb-agreement}
}
```

## License

Code: MIT ([`LICENSE`](LICENSE)). Sentences, scores, results and notes: CC BY 4.0
([`LICENSE-DATA`](LICENSE-DATA)). The paper (`paper.pdf`) is not covered by these licenses; all rights
remain with the author.
