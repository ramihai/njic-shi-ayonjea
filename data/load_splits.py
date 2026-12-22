"""Rebuild the splits' text locally from the gated CSV and the committed row IDs.

From the command line, `python data/load_splits.py` writes data/raw/splits/ (local only):
    train.ron, train.rup, dev.ron, dev.rup, test.ron, test.rup   one sentence per line
    train.source, dev.source, test.source                       the source of each line

From Python:
    from load_splits import load_split
    dev = load_split("dev")   # row_id, source, authors_split, ron, rup_cunia
"""
import hashlib
import json

import prepare_corpus
from common import CLEAN_V1, DATA, RAW_CSV, load_clean

SPLITS = DATA / "splits"
NAMES = ("train", "dev", "test")


def clean_corpus():
    """The clean corpus, built if needed and checked against the splits' manifest."""
    expected = json.loads((SPLITS / "manifest.json").read_text())["clean_v1_sha256"]
    current = lambda: hashlib.sha256(CLEAN_V1.read_bytes()).hexdigest() if CLEAN_V1.exists() else None
    if current() != expected:
        if not RAW_CSV.exists():
            raise SystemExit(f"{RAW_CSV} is missing. data/README.md explains how to download it.")
        prepare_corpus.main()
    if current() != expected:
        raise SystemExit("The clean corpus does not match data/splits/manifest.json. Check that the CSV is "
                         "the revision named in data/README.md and that your checkout is up to date.")
    return load_clean()


def load_split(name, corpus=None):
    """One split as a DataFrame, in the order of its .ids file."""
    corpus = clean_corpus() if corpus is None else corpus
    ids = (SPLITS / f"{name}.ids").read_text().split()
    return corpus.set_index("row_id", drop=False).loc[ids].reset_index(drop=True)


def main():
    out = DATA / "raw" / "splits"
    out.mkdir(parents=True, exist_ok=True)
    corpus = clean_corpus()
    for name in NAMES:
        part = load_split(name, corpus)
        for suffix, column in (("ron", "ron"), ("rup", "rup_cunia"), ("source", "source")):
            (out / f"{name}.{suffix}").write_text("".join(f"{t}\n" for t in part[column]), encoding="utf-8")
        print(f"{name:6}{len(part):6} pairs -> {out / name}.ron, .rup, .source")


if __name__ == "__main__":
    main()
