# Data

The corpus is [aronlp/aromanian-romanian-MT-corpus-limited](https://huggingface.co/datasets/aronlp/aromanian-romanian-MT-corpus-limited), a gated dataset under CC BY-NC 4.0. It cannot be redistributed, so this repo holds scripts, row IDs and aggregate counts, never corpus text. `data/raw/` is in `.gitignore`.

## Get the data

1. Accept the terms on the dataset page with your own Hugging Face account, then run `hf auth login`.
2. From the repo root, with `pandas` and `huggingface_hub` installed:

```bash
hf download aronlp/aromanian-romanian-MT-corpus-limited aromanian-romanian-MT-corpus-limited.csv --repo-type dataset --revision 4bb0f29fd4a37537eb1db850b788aedcddff5cb7 --local-dir data/raw
```

The file is 16,756,707 bytes, SHA-256 `589fc68688082b9ed8f13dd36fdad48cb2bf5f49de8e6994fa73e326086cc61b`.

## Columns

| Column | Content |
|---|---|
| first column, no name | Row ID: unique, but with gaps, because this is a subset of a larger corpus. Our splits use this ID, not the line number. |
| `ron` | Romanian |
| `rup_cunia` | Aromanian in the Cunia spelling, which the baseline notebook scores against |
| `rup_diaro` | The same Aromanian text in the DIARO spelling |
| `source` | One of 10 texts |
| `split` | The corpus authors' `train` or `val`; `n/a` for all of `eroi_patati` |

Load it with `keep_default_na=False`. Otherwise pandas turns the split value `n/a` into a missing value.

## What is in it

77,210 pairs. Character columns are medians. Duplicates ignore case and punctuation.

| Source | Pairs | Authors' train / val | Words ron, p5 / median / p95 | Words rup, p5 / median / p95 | Chars ron | Chars rup | Empty | Duplicates |
|---|--:|--:|--:|--:|--:|--:|--:|--:|
| `bible` | 30,535 | 29,004 / 1,531 | 6 / 17 / 38 | 5 / 14 / 32 | 93 | 100 | 1 | 152 |
| `dictionar_cuvinte` | 27,310 | 25,915 / 1,395 | 1 / 1 / 3 | 1 / 1 / 1 | 7 | 7 | 12 | 663 |
| `eroi_patati` | 6,931 | none | 3 / 11 / 31 | 3 / 10 / 29 | 62 | 61 | 0 | 130 |
| `tom_sawyer` | 3,134 | 2,963 / 171 | 3 / 10 / 29 | 2 / 10 / 28 | 55 | 55 | 0 | 31 |
| `george_vranea` | 2,252 | 2,137 / 115 | 1 / 3 / 7 | 1 / 3 / 6 | 20 | 21 | 0 | 116 |
| `divina_comedie` | 2,243 | 2,133 / 110 | 2 / 6 / 10 | 2 / 6 / 8 | 37 | 38 | 0 | 27 |
| `dictionar_expresii` | 2,154 | 2,038 / 116 | 1 / 2 / 4 | 1 / 3 / 5 | 11 | 13 | 0 | 6 |
| `un_veac_de_poezie_aromana` | 1,765 | 1,663 / 102 | 4 / 13 / 28 | 4 / 12 / 26 | 75 | 80 | 0 | 3 |
| `micul_print` | 623 | 591 / 32 | 1 / 6 / 13 | 1 / 5 / 12 | 31 | 31 | 0 | 12 |
| `tao_tza` | 263 | 246 / 17 | 3 / 5 / 8 | 3 / 5 / 8 | 30 | 31 | 0 | 0 |

## Alignment and spelling

The corpus paper ([Jerpelea et al., 2025](https://aclanthology.org/2025.coling-main.481/), section 3) says how each text was aligned. As a check, `explore_corpus.py` compares the letter trigrams of each pair with those of 20 mismatched pairs of similar length from the same source. The table shows how often the real pair is the closest match; chance is 5%. A free translation also lowers this score, so it ranks sources and does not count errors.

| Source | How it was aligned | Length ratio p1 / median / p99 | Beats 20 random pairs | `ã` per 100 letters |
|---|---|--:|--:|--:|
| `bible` | by verse; Aromanian side is OCR | 0.67 / 0.93 / 1.62 | 92% | 3.2 |
| `dictionar_cuvinte` | word list | 0.36 / 0.90 / 3.50 | not tested | 7.2 |
| `eroi_patati` | not described in the paper | 0.64 / 1.01 / 1.58 | 75% | 6.5 |
| `tom_sawyer` | **automatic** | 0.64 / 0.99 / 1.50 | 77% | 6.9 |
| `george_vranea` | verse by verse | 0.58 / 0.94 / 1.54 | 83% | 5.4 |
| `divina_comedie` | **automatic** | 0.70 / 0.97 / 1.97 | 72% | 6.0 |
| `dictionar_expresii` | phrase list | 0.21 / 0.86 / 3.20 | 40% | 6.4 |
| `un_veac_de_poezie_aromana` | **automatic**, from OCR | 0.60 / 0.94 / 1.32 | 71% | 6.3 |
| `micul_print` | **automatic** | 0.48 / 1.00 / 1.40 | 60% | 0.0 |
| `tao_tza` | **automatic** | 0.55 / 0.95 / 1.63 | 62% | 6.2 |

## Issues found

- **`micul_print` has no `ã` at all.** Its Aromanian side lost its diacritics, so it does not follow Cunia.
- **`bible` is short of `ã`** (about half the rate of the other texts), and its Aromanian side comes from OCR, with errors such as a lowercase `l` for a capital `I`.
- **`eroi_patati` has page furniture in the text:** 203 Romanian rows contain a running page header, and 105 Aromanian rows start with a number.
- **`ǎ` (caron) appears in place of the right letter** in 261 Cunia rows, all in `un_veac_de_poezie_aromana` (should be `ã`), and in 40 Romanian rows (should be `ă`).
- **1,140 duplicate pairs**, and 13 pairs with an empty side.
- **Nothing to fix for Unicode:** every row is already NFC, with no cedilla `ş` or `ţ` and no invisible characters. The cleaning still applies these steps, because other text (crawls, the hidden test set) may need them.

## The authors' split

For seven sources the `train` and `val` counts equal the train and dev counts in Table 1 of the paper. `micul_print` differs: the paper kept all of it out of training. The paper does not describe `dictionar_cuvinte` or `eroi_patati`.

The `val` rows are not clean as they stand: 1,313 of 3,589 share a side with a `train` row, 1,178 of them in `dictionar_cuvinte`. Without that dictionary, 2,059 of 2,194 are clean.

The baseline notebook says the corpus "has been used to train the NLLB checkpoint". It does not say whether the `val` rows or `eroi_patati` were included.

## Cleaning

`python data/prepare_corpus.py` turns the CSV into `data/raw/clean_v1.tsv` (local only) and logs every removal per source in `data/stats/clean_v1.json`. 77,210 pairs go in and 74,659 come out. The reasons for each rule are in [decisions.md](../decisions.md).

| Step | Effect | Pairs | Mostly in |
|---|---|--:|---|
| 1. Leave out `micul_print` | removes | 623 | `micul_print` |
| 2. Normalize Unicode, spaces and stray letters | edits | 304 | `un_veac_de_poezie_aromana` |
| 3. Strip page headers, page and chapter numbers, scanner notes | edits | 327 | `eroi_patati` |
| 4. Drop pairs with no letters on one side | removes | 60 | `dictionar_cuvinte` 34, `un_veac_de_poezie_aromana` 19, `george_vranea` 3 |
| 5. Drop publisher details | removes | 1 | `eroi_patati` |
| 6. Drop pairs with a page number inside the Aromanian sentence | removes | 169 | `eroi_patati` |
| 7. Drop pairs with a length ratio outside 0.5 to 2.0 | removes | 334 | `bible` 296, `divina_comedie` 22, `un_veac_de_poezie_aromana` 7 |
| 8. Drop duplicates, ignoring case and punctuation | removes | 1,364 | `dictionar_cuvinte` 773, `bible` 156, `eroi_patati` 137 |

In Python, from a script in `data/`:

```python
from common import load_clean, normalize

pairs = load_clean()  # row_id, source, authors_split, ron, rup_cunia
normalize("un text", "ron")  # the same function for any new text; "rup" for Aromanian
```

## Splits

`data/splits/` holds the splits as row IDs, because the text cannot be redistributed. To get the text, download the CSV (above) and run this from the repo root:

```bash
python data/load_splits.py
```

It cleans the corpus if needed, checks it against the checksums in `data/splits/manifest.json`, and writes `train`, `dev` and `test` to `data/raw/splits/`. Each split has a `.ron`, a `.rup` and a `.source` file that line up line by line. In Python, from a script in `data/`:

```python
from load_splits import load_split

dev = load_split("dev")  # row_id, source, authors_split, ron, rup_cunia
```

| Source | Train | Dev | Test |
|---|--:|--:|--:|
| `bible` | 29,201 | 440 | 440 |
| `dictionar_cuvinte` | 26,503 | 0 | 0 |
| `eroi_patati` | 6,012 | 291 | 310 |
| `tom_sawyer` | 2,928 | 82 | 82 |
| `divina_comedie` | 2,090 | 52 | 52 |
| `george_vranea` | 2,021 | 51 | 52 |
| `dictionar_expresii` | 2,007 | 19 | 20 |
| `un_veac_de_poezie_aromana` | 1,637 | 49 | 50 |
| `tao_tza` | 243 | 8 | 9 |
| **Total** | **72,642** | **992** | **1,015** |

- Dev and test take the authors' `val` rows (701 and 705 pairs), with the Bible capped at 440 per set, plus whole chapters of `eroi_patati`: 20 and 32 in dev, 10 and 27 in test.
- No sentence of dev or test occurs in train or in the other set, in either language, ignoring case and punctuation.
- Small sources have few pairs (`tao_tza` has 8 and 9), so their own scores are only indicative.
- **Choose models on dev only.** Test is for the final numbers.

`python data/make_splits.py` rebuilds the splits from seed 2027.

## Reproduce the statistics

`python data/explore_corpus.py` rebuilds `data/stats/explore.json`, the source of the numbers above.
