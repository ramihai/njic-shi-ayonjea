"""M3: build the train, dev and test splits as lists of row IDs.

Usage: python data/make_splits.py   (run data/prepare_corpus.py first)
Reads  data/raw/clean_v1.tsv and the raw CSV
Writes data/splits/{train,dev,test}.ids   one row ID per line, safe to commit
       data/splits/manifest.json          seed, checksums and counts

Dev and test take the authors' val rows, with the Bible capped, plus whole chapters of
eroi_patati. The reasons are in decisions.md. To use the splits, see load_splits.py.
"""
import hashlib
import json
import random
import re
from itertools import combinations

from common import CLEAN_V1, DATA, RAW_CSV, fold, load_clean, load_raw

SEED = 2027
BIBLE_PER_SET = 440
NOVEL = "eroi_patati"
NOVEL_PER_SET = (290, 310)  # accepted size of a set's chapters, in pairs
CHAPTER_START = re.compile(r"\bCapitolul (\d+) ")


def sha256(path):
    return hashlib.sha256(path.read_bytes()).hexdigest()


def novel_chapters():
    """{chapter number: (first row ID, first row ID after it)}, from the raw chapter headings.

    Some headings are lost, so a chapter counts only if the next heading found is the
    next chapter's; otherwise its end is unknown.
    """
    raw = load_raw()
    novel = raw[raw.source == NOVEL]
    starts = [(int(m.group(1)), int(i)) for i, m in zip(novel.row_id, novel.ron.map(CHAPTER_START.search)) if m]
    assert starts == sorted(starts), "chapters out of order"
    return {n: (a, b) for (n, a), (m, b) in zip(starts, starts[1:]) if m == n + 1}


def pick_chapters(sizes, rng):
    """Two disjoint groups of chapters, each with about 300 pairs."""
    chapters = sorted(sizes)
    rng.shuffle(chapters)
    low, high = NOVEL_PER_SET
    fits = [set(c) for k in (2, 3) for c in combinations(chapters, k) if low <= sum(sizes[n] for n in c) <= high]
    dev = fits[0]
    test = next(c for c in fits if not c & dev)
    return sorted(dev), sorted(test)


def main():
    rng = random.Random(SEED)
    df = load_clean()
    df = df.assign(n=df.row_id.astype(int), ron_key=df.ron.map(fold), rup_key=df.rup_cunia.map(fold))
    df = df.sort_values("n").reset_index(drop=True)
    dev, test = [], []

    # 1. The authors' val rows that share neither side with their train rows.
    authors_train = df[df.authors_split == "train"]
    val = df[(df.authors_split == "val") & (df.source != "dictionar_cuvinte")]
    val = val[~val.ron_key.isin(set(authors_train.ron_key)) & ~val.rup_key.isin(set(authors_train.rup_key))]
    for source, group in sorted(val.groupby("source")):
        ids = group.n.tolist()
        rng.shuffle(ids)
        half = BIBLE_PER_SET if source == "bible" else len(ids) // 2
        dev += ids[:half]
        test += ids[half:2 * half] if source == "bible" else ids[half:]

    # 2. Whole chapters of the novel, which has no val rows.
    novel = df[df.source == NOVEL]
    spans = novel_chapters()
    members = {c: novel[(novel.n >= a) & (novel.n < b)].n.tolist() for c, (a, b) in spans.items()}
    dev_chapters, test_chapters = pick_chapters({c: len(m) for c, m in members.items()}, rng)
    dev += [i for c in dev_chapters for i in members[c]]
    test += [i for c in test_chapters for i in members[c]]

    # 3. No sentence may occur twice within dev and test, on either side.
    held = df[df.n.isin(set(dev) | set(test))]
    repeated = held[held.ron_key.duplicated(keep=False) | held.rup_key.duplicated(keep=False)]
    held = held[~held.n.isin(set(repeated.n))]
    dev = held[held.n.isin(set(dev))]
    test = held[held.n.isin(set(test))]

    # 4. Everything else trains, except rows that share a side with dev or test.
    rest = df[~df.n.isin(set(held.n) | set(repeated.n))]
    leaks = rest.ron_key.isin(set(held.ron_key)) | rest.rup_key.isin(set(held.rup_key))
    train = rest[~leaks]

    out = DATA / "splits"
    out.mkdir(exist_ok=True)
    splits = {"train": train, "dev": dev, "test": test}
    for name, part in splits.items():
        (out / f"{name}.ids").write_text("".join(f"{i}\n" for i in part.n))
    counts = lambda part: {s: int(n) for s, n in part.source.value_counts().items()}
    manifest = {
        "seed": SEED,
        "csv_sha256": sha256(RAW_CSV),
        "clean_v1_sha256": sha256(CLEAN_V1),
        "ids_sha256": {name: sha256(out / f"{name}.ids") for name in splits},
        "pairs": {name: len(part) for name, part in splits.items()},
        "by_source": {name: counts(part) for name, part in splits.items()},
        "from_authors_val": {name: int((part.authors_split == "val").sum()) for name, part in splits.items()},
        "novel_chapters": {"dev": dev_chapters, "test": test_chapters},
        "left_out": {"repeated_within_dev_and_test": len(repeated), "shares_a_side_with_dev_or_test": counts(rest[leaks])},
    }
    (out / "manifest.json").write_text(json.dumps(manifest, indent=2) + "\n")
    print(json.dumps(manifest, indent=1))


if __name__ == "__main__":
    main()
