"""M2: clean the Romanian-Aromanian corpus.

Usage: python data/prepare_corpus.py
Reads  data/raw/aromanian-romanian-MT-corpus-limited.csv
Writes data/raw/clean_v1.tsv     row_id, source, authors_split, ron, rup_cunia (local only)
       data/stats/clean_v1.json  pairs removed per step and source (safe to commit)

The reasons for each rule are in decisions.md.
"""
import csv
import hashlib
import json
import re
from collections import Counter

import pandas as pd

from common import CLEAN_V1, DATA, RAW_CSV, fold, is_dictionary, load_raw, normalize

EXCLUDED_SOURCES = ["micul_print"]
RATIO_LOW, RATIO_HIGH = 0.5, 2.0  # characters ron / rup_cunia
RATIO_MIN_CHARS = 20              # the longer side; shorter texts vary too much

PAGE_HEADER = re.compile(r"(?:EROI PĂTAȚI|CORNELIA GOLNA) \d+")
SCANNER_NOTE = re.compile(r"scanned with CamScanner", re.I)
CHAPTER = re.compile(r"^\d+ Capitolul \d+ ")
LEADING_NUMBERS = re.compile(r"^(?:\d+ ){1,2}(?=\D)")
PAGE_IN_TEXT = re.compile(r"(?<![\d.,:])\b\d{2,3}\b(?![\d.,:%])")
FRONT_MATTER = re.compile(r"@|ISBN|https?:|www\.", re.I)
PAGED_SOURCES = ["eroi_patati", "un_veac_de_poezie_aromana"]


def numbers(text):
    return set(re.findall(r"\d+", text))


def strip_page_furniture(row):
    """Remove headers, scanner notes and page or chapter numbers at the start of a text."""
    ron = SCANNER_NOTE.sub(" ", PAGE_HEADER.sub(" ", row.ron))
    ron = CHAPTER.sub("", " ".join(ron.split()))
    rup = row.rup_cunia
    for_ron, for_rup = LEADING_NUMBERS.match(ron), LEADING_NUMBERS.match(rup)
    # A number that the other side has too belongs to the sentence.
    if for_ron and not numbers(for_ron.group()) & numbers(rup):
        ron = ron[for_ron.end():]
    if for_rup and not numbers(for_rup.group()) & numbers(ron):
        rup = rup[for_rup.end():]
    return pd.Series({"ron": ron.strip(), "rup_cunia": rup.strip()})


def page_number_in_text(row):
    """A 2-3 digit number inside the Aromanian text that the Romanian side lacks."""
    return bool(set(PAGE_IN_TEXT.findall(row.rup_cunia)) - numbers(row.ron))


def main():
    df = load_raw().rename(columns={"split": "authors_split"})
    order = df.source.value_counts().index.tolist()
    log = {"csv_sha256": hashlib.sha256(RAW_CSV.read_bytes()).hexdigest(), "pairs_in": len(df),
           "rules": {"excluded_sources": EXCLUDED_SOURCES, "ratio": [RATIO_LOW, RATIO_HIGH],
                     "ratio_min_chars": RATIO_MIN_CHARS},
           "edited": {}, "removed": {}}
    per_source = lambda mask: {s: int(n) for s, n in df[mask].source.value_counts().items()}

    def drop(step, mask):
        nonlocal df
        log["removed"][step] = {"total": int(mask.sum()), "by_source": per_source(mask)}
        df = df[~mask]

    drop("excluded_source", df.source.isin(EXCLUDED_SOURCES))

    before = df[["ron", "rup_cunia"]]
    df = df.assign(ron=df.ron.map(lambda t: normalize(t, "ron")),
                   rup_cunia=df.rup_cunia.map(lambda t: normalize(t, "rup")))
    changed = (df[["ron", "rup_cunia"]] != before).any(axis=1)
    log["edited"]["normalize"] = {"total": int(changed.sum()), "by_source": per_source(changed)}

    before = df[["ron", "rup_cunia"]]
    paged = df.source.isin(PAGED_SOURCES)
    df = df.copy()
    df.loc[paged, ["ron", "rup_cunia"]] = df[paged].apply(strip_page_furniture, axis=1)
    changed = (df[["ron", "rup_cunia"]] != before).any(axis=1)
    log["edited"]["page_furniture"] = {"total": int(changed.sum()), "by_source": per_source(changed)}

    has_letter = lambda t: any(c.isalpha() for c in t)
    drop("empty_side", ~(df.ron.map(has_letter) & df.rup_cunia.map(has_letter)))
    drop("front_matter", df.ron.str.contains(FRONT_MATTER) | df.rup_cunia.str.contains(FRONT_MATTER))
    drop("page_number_in_text", (df.source == "eroi_patati") & df.apply(page_number_in_text, axis=1))

    n_ron, n_rup = df.ron.str.len(), df.rup_cunia.str.len()
    ratio = n_ron / n_rup
    drop("length_ratio", ~is_dictionary(df) & (pd.concat([n_ron, n_rup], axis=1).max(axis=1) >= RATIO_MIN_CHARS)
         & ((ratio < RATIO_LOW) | (ratio > RATIO_HIGH)))

    # Of several copies keep the authors' train row, so that a val row left in the
    # corpus is one that does not also occur in train.
    key = df.ron.map(fold) + "\t" + df.rup_cunia.map(fold)
    ranked = df.assign(key=key, in_val=df.authors_split != "train", n=df.row_id.astype(int))
    kept = ranked.sort_values(["in_val", "n"]).drop_duplicates("key").index
    drop("duplicate", ~df.index.isin(kept))

    log["pairs_out"] = len(df)
    log["pairs_out_by_source"] = {s: int((df.source == s).sum()) for s in order if s not in EXCLUDED_SOURCES}
    df = df[["row_id", "source", "authors_split", "ron", "rup_cunia"]]
    df.to_csv(CLEAN_V1, sep="\t", index=False, quoting=csv.QUOTE_NONE, lineterminator="\n")
    log["clean_v1_sha256"] = hashlib.sha256(CLEAN_V1.read_bytes()).hexdigest()
    (DATA / "stats").mkdir(exist_ok=True)
    (DATA / "stats" / "clean_v1.json").write_text(json.dumps(log, ensure_ascii=False, indent=2) + "\n")

    print(f"{log['pairs_in']} pairs in, {log['pairs_out']} out")
    for kind in ("edited", "removed"):
        for step, v in log[kind].items():
            print(f"  {kind:8}{step:20}{v['total']:6}  {v['by_source']}")
    print(" ", log["pairs_out_by_source"])


if __name__ == "__main__":
    main()
