"""Write data/sentences.csv.gz (see PLAN.md). Usage: generate.py   (run in tense_words/)

Gray's words are read back from the pretest prefixes, main-study words from the main study."""
import sys

import pandas as pd

sys.path.insert(0, "../mainstudy")
from lexicon import VERBS  # main-study verbs: lemma -> past  # noqa: E402

GRAY_PAST = dict(accuse="accused", admire="admired", attack="attacked", blame="blamed",
                 consult="consulted", criticize="criticized", follow="followed",
                 ignore="ignored", insult="insulted", interrupt="interrupted",
                 invite="invited", praise="praised", protect="protected",
                 question="questioned", support="supported")


def third(lemma):
    from lexicon import third_person
    return third_person(lemma)


def lemma_of(form, past):
    for lemma in past:
        if form in (lemma, third(lemma)):
            return lemma
    raise ValueError(form)


def rows_for(words, family, pattern, n1, n2, n3, v2, v3, past, adv):
    """n1..n3 as they appear in the sentence; v2, v3 lemmas."""
    cop = "are" if pattern[0] == "P" else "is"
    v3_pres = third(v3) if pattern[2] == "S" else v3
    heads = {"B_pres": f"The {n1} that the {n2} that the {n3} {v3_pres}",
             "B_past": f"The {n1} that the {n2} that the {n3} {past}",
             "E": f"The {n1} that the {n2} near the {n3}"}
    for length in ("s", "l") if words == "main" else ("s",):
        for key, head in heads.items():
            prefix = f"{head} {adv}" if length == "l" else head
            yield dict(words=words, family=family, cell=f"{key}_{length}", pattern=pattern,
                       prefix=prefix, sg=third(v2), pl=v2, cop=cop, v2=v2, v3=v3)


def build():
    out = []
    old = pd.read_csv("../pretest/results/raw/gpt2_B.csv.gz")
    for r in old[old.checkpoint == "COPULA"].sort_values("family_id").itertuples():
        w = r.prefix.split()
        assert len(w) == 10
        n = (w[1], w[4], w[7])
        stems = [x[:-1] if p == "P" else x for x, p in zip(n, r.nums)]
        v3, v2 = lemma_of(w[8], GRAY_PAST), lemma_of(w[9], GRAY_PAST)
        assert w[8] == (v3 if r.nums[2] == "P" else third(v3))
        assert w[9] == (v2 if r.nums[1] == "P" else third(v2))
        for row in rows_for("gray", r.family_id, r.nums, *n, v2, v3, GRAY_PAST[v3], None):
            out.append(dict(row, n1=stems[0], n2=stems[1], n3=stems[2]))
    main = pd.read_csv("../mainstudy/data/sentences.csv.gz")
    prefixes = main.set_index(["family", "cell"]).prefix
    for f in main.drop_duplicates("family").itertuples():
        head = prefixes[f.family, "V2_pp_1_s"].split()
        n = (head[1], head[4], head[7])
        for row in rows_for("main", f.family, f.pattern, *n, f.v2, f.v3, VERBS[f.v3], f.adv):
            out.append(dict(row, n1=f.n1, n2=f.n2, n3=f.n3))
            # the sentences that exist in the main study must be the same strings
            old_cell = {"B_past": "V2_orc_1", "E": "V2_pp_1"}.get(row["cell"][:-2])
            if old_cell:
                assert row["prefix"] == prefixes[f.family, f"{old_cell}_{row['cell'][-1]}"]
    return pd.DataFrame(out)


if __name__ == "__main__":
    out = build()
    out.to_csv("data/sentences.csv.gz", index=False, compression={"method": "gzip", "mtime": 0})
    print(out.groupby(["words", "cell"]).size())
