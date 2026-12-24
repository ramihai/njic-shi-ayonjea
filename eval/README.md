# Evaluation

Every score in the project comes from `eval/score.py`, so that all systems are measured the same way.

## Score a system

Set up once, from the repo root. The corpus has to be downloaded first ([data/README.md](../data/README.md)).

```bash
pip install -r eval/requirements.txt
python data/load_splits.py
```

1. Translate `data/raw/splits/dev.ron` (or `dev.rup`) with your system, one translation per line, in the same order. Leave a line empty if the system gives no output.
2. Score the file:

```bash
python eval/score.py my_output.txt --system student-s --split dev --direction ron-rup
```

`--direction` is `ron-rup` (Romanian to Aromanian) or `rup-ron`. **Choose models on dev only.** Test is for the final numbers.

This prints the scores and writes two files. Scoring the same system, split and direction again replaces them.

| File | Contents | In Git |
|---|---|---|
| `results/<system>/<split>.<direction>.json` | Scores, no text | Yes |
| `results/<system>/<split>.<direction>.hyp` | A copy of the translations | No, share it privately |

The significance tests need the `.hyp` files, so keep them.

## What is measured

- **chrF++** is the main score: sacreBLEU's chrF with `word_order=2`. **BLEU** is the second one. Both use the settings of the baseline's notebook.
- **Encoding is repaired first**, in the output and the reference alike, with `normalize()` from `data/common.py`. It turns `ş`/`ţ` into `ș`/`ț`, for example, and fixes spacing. It does not change words or add missing diacritics. `scores_without_repair` in the JSON holds the scores of the text exactly as the system wrote it.
- **Aromanian is compared with the Cunia spelling.** `--reference diaro` compares with DIARO instead and saves to `<split>.ron-rup.diaro.json`. Convert the output to DIARO first: a perfect Cunia translation of dev gets only 63 chrF++ against DIARO.
- **Per source:** `by_source` has the scores for each text, and `by_origin` those for the authors' `val` rows alone, which the baseline may not have seen. Sources with few pairs, such as `tao_tza`, are only indicative.

The JSON also has the sacreBLEU signatures, the number of empty outputs, checksums of the translations and the split, and the commit. A commit that ends in `+uncommitted` means that the code in `eval/` or `data/` had changes that were not committed.

## BERTScore

`--bertscore` adds BERTScore F1 (multilingual BERT). It needs `pip install -r eval/requirements-bertscore.txt` and downloads a 714 MB model on first use. Treat it as a side note:

- It separates systems poorly. Romanian references with every third word deleted still get 87, against 56 chrF++ and 13 BLEU.
- As far as we know, the model was not trained on Aromanian, so scores for Aromanian output are a rough guide at best.

## The baseline

[results/baseline/README.md](../results/baseline/README.md) has the scores to beat. To reproduce them:

```bash
pip install -r eval/requirements-baseline.txt
python eval/translate_baseline.py --split dev --direction ron-rup
python eval/score.py results/baseline/dev.ron-rup.hyp --system baseline --split dev --direction ron-rup
```

The first run downloads the model (2.5 GB) and converts it. `python eval/seen_data_test.py` then tests whether the baseline was trained on the authors' `val` rows.

## Tests

```bash
pip install pytest
python -m pytest eval/tests
```

They check the scores against the metrics' definitions, the notebook's sacreBLEU calls and fixed values, and check that the references score 100 against themselves.
