# Code and data: subject-verb agreement at the middle verb in language models

Alexander H. Flisiak. Everything needed to check the numbers of the paper.

| Folder | Content |
| --- | --- |
| `mainstudy/` | plan fixed before the run, sentences, scoring and analysis code, raw scores, results |
| `tense_words/` | follow-up on the tense of the inner verb and the word list, same layout |
| `newer_models/` | added run on three newer models, decided after the main study |
| `pretest/` | pretest on the sentences of Gray (2026), plan, code, raw scores |
| `draft/` | `make_tables.py` (tables of the paper and all post hoc analyses), `check_numbers.py` |
| `figures/` | `make_figures.R` |
| `paper.pdf` | the paper |

## Recompute without model runs

Python 3.12 with numpy, pandas, scipy; R 4.3 with ggplot2 and lme4.

    cd draft && python3 make_tables.py && python3 check_numbers.py
    Rscript figures/make_figures.R

The model runs are described in `mainstudy/README.md` and in the head of each `run.py`. They
download the models at pinned revisions.

## Notes

- The plans are as fixed before each run; only the wording of who approved them was shortened.
- Some result files mention `../review/...`: internal recomputations that are not part of this release.
- The pretest and the follow-up contain sentences from CE-Agree (D. M. Gray, CC BY 4.0,
  https://github.com/dmgray2/agreement-interference); the pretest scoring follows that repository's
  `score_minpairs.py` (MIT).

## License

Code: MIT (`LICENSE`). Sentences, scores, results and text: CC BY 4.0 (`LICENSE-DATA`).
The paper (`paper.pdf`) is not covered by these licenses; all rights remain with the author.
