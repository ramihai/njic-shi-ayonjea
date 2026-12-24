"""Was the baseline trained on the authors' val rows?

Usage: python eval/seen_data_test.py   (after translating and scoring dev and test)
Writes results/baseline/seen_data.json, which holds no text.

Pairs the val rows of dev with rows the authors marked train: same source, similar
length, and no sentence that occurs twice. The baseline has surely seen the train rows.
If it does clearly better on them than on val, it probably did not see val.

Two measures, per direction:
- chrF++ of its translations
- the log-probability per token it gives the reference
"""
import json
import sys
from pathlib import Path

import numpy as np

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT / "eval"))
from score import load_split, metrics, normalize, read_hypotheses, score  # noqa: E402
from translate_baseline import COLUMNS, LANGS, Baseline  # noqa: E402
from common import fold  # noqa: E402

SEED = 2027
TRIALS = 10_000


def matched_train_rows(val, train, rng):
    """For each val row, a random train row from its source, among the 20 closest in length."""
    train = train[train.authors_split == "train"]
    for column in ("ron", "rup_cunia"):
        train = train[~train[column].map(fold).duplicated(keep=False)]
    picked = []
    for source, rows in val.groupby("source", sort=True):
        pool = train[train.source == source]
        lengths, free = pool.ron.str.len().to_numpy(), np.ones(len(pool), dtype=bool)
        for n in rows.ron.str.len():
            nearest = np.argsort(np.where(free, np.abs(lengths - n), np.inf), kind="stable")[:20]
            i = rng.choice(nearest)
            free[i] = False
            picked.append(pool.index[i])
    return train.loc[picked].reset_index(drop=True)


def log_probs(baseline, sources, references, source, target):
    """Average log-probability per token of each reference, given its source sentence."""
    outputs = [t[:-1] for t in baseline.tokens(references, target)]  # score_batch adds the final </s> itself
    results = baseline.model.score_batch(baseline.tokens(sources, source), outputs, max_batch_size=16)
    return np.array([np.mean(r.log_probs[1:]) for r in results])  # [0] is the language code


def interval(a, b, rng):
    """Difference of means a - b with a 95% bootstrap interval over the sentences."""
    draw = lambda x: x[rng.integers(0, len(x), (TRIALS, len(x)))].mean(axis=1)
    low, high = np.percentile(draw(a) - draw(b), [2.5, 97.5])
    return {"difference": round(float(a.mean() - b.mean()), 3), "ci95": [round(float(low), 3), round(float(high), 3)]}


def main():
    rng = np.random.default_rng(SEED)
    dev = load_split("dev")
    is_val = (dev.authors_split == "val").to_numpy()
    val = dev[is_val].reset_index(drop=True)
    train = matched_train_rows(val, load_split("train"), rng)
    baseline = Baseline()
    chrf = metrics()["chrf++"]
    out = {"seed": SEED, "pairs_per_group": len(val),
           "mean_ron_chars": {"train": round(train.ron.str.len().mean(), 1), "val": round(val.ron.str.len().mean(), 1)}}
    for direction in ("ron-rup", "rup-ron"):
        source, target = direction.split("-")
        saved = read_hypotheses(ROOT / "results" / "baseline" / f"dev.{direction}.hyp", len(dev))
        hyps = {"train": baseline.translate(train[COLUMNS[source]].tolist(), source, target),
                "val": [h for h, keep in zip(saved, is_val) if keep]}
        result, sentence, logp = {}, {}, {}
        for name, rows in (("train", train), ("val", val)):
            refs = rows[COLUMNS[target]].tolist()
            fixed = [normalize(h, target) for h in hyps[name]]
            sentence[name] = np.array([chrf.sentence_score(h, [r]).score for h, r in zip(fixed, refs)])
            logp[name] = log_probs(baseline, rows[COLUMNS[source]].tolist(), refs, source, target)
            result[name] = {**score(fixed, refs)[0], "logprob_per_token": round(float(logp[name].mean()), 3)}
        result["train_minus_val"] = {"sentence_chrf++": interval(sentence["train"], sentence["val"], rng),
                                     "logprob_per_token": interval(logp["train"], logp["val"], rng)}
        result["by_source"] = {
            s: {"pairs": int((val.source == s).sum()),
                **{f"{name}_{m}": round(float(x[name][(rows.source == s).to_numpy()].mean()), 2)
                   for m, x in (("sentence_chrf++", sentence), ("logprob", logp))
                   for name, rows in (("train", train), ("val", val))}}
            for s in sorted(val.source.unique())}
        out[direction] = result
    path = ROOT / "results" / "baseline" / "seen_data.json"
    path.write_text(json.dumps(out, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
    print(json.dumps(out, ensure_ascii=False, indent=2))


if __name__ == "__main__":
    main()
