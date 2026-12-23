"""Loading and text normalization shared by the data scripts."""
import csv
import re
import unicodedata
from pathlib import Path

import pandas as pd

DATA = Path(__file__).resolve().parent
RAW_CSV = DATA / "raw" / "aromanian-romanian-MT-corpus-limited.csv"
CLEAN_V1 = DATA / "raw" / "clean_v1.tsv"

INVISIBLE = "\u200b\u200c\u200d\u2060\ufeff\u00ad"
_DROP_INVISIBLE = {ord(c): None for c in INVISIBLE}
_CEDILLA = str.maketrans("şŞţŢ", "șȘțȚ")
_STRAY_A = {
    "ron": str.maketrans("ǎǍãÃ", "ăĂăĂ"),  # Romanian has neither ǎ nor ã
    "rup": str.maketrans("ǎǍ", "ãÃ"),      # Cunia writes this vowel ã
    "rup_diaro": str.maketrans("ǎǍ", "ăĂ"),  # DIARO writes it ă
}


def normalize(text, lang):
    """Normalize one sentence. lang is "ron", "rup" (Aromanian in Cunia
    spelling) or "rup_diaro".

    Used for the corpus, the monolingual text and, if the scoring does the same, the
    hidden test set. It only repairs encoding and spacing and never removes words.
    """
    text = unicodedata.normalize("NFC", text)
    text = text.translate(_DROP_INVISIBLE).translate(_CEDILLA).translate(_STRAY_A[lang])
    return " ".join(text.split())  # split() also covers non-breaking spaces


def fold(text):
    """Key for near-duplicates: lowercase, letters and digits only, single spaces."""
    return re.sub(r"[\W_]+", " ", unicodedata.normalize("NFC", text).lower()).strip()


def is_dictionary(df):
    return df.source.str.startswith("dictionar")


def load_raw():
    # keep_default_na=False: the split value "n/a" and words like "null" are text.
    df = pd.read_csv(RAW_CSV, dtype=str, keep_default_na=False)
    return df.rename(columns={"Unnamed: 0": "row_id"})


def load_clean(path=CLEAN_V1):
    return pd.read_csv(path, sep="\t", dtype=str, keep_default_na=False, quoting=csv.QUOTE_NONE)
