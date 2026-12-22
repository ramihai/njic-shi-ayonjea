"""M1: per-source statistics of the Romanian-Aromanian corpus.

Usage: python data/explore_corpus.py
Reads  data/raw/aromanian-romanian-MT-corpus-limited.csv (gated, never committed)
Writes data/stats/explore.json          aggregate numbers only, safe to commit
       data/raw/alignment_suspects.tsv  corpus text, local only
"""
import hashlib
import json
import random
import re
import unicodedata
from collections import Counter, defaultdict

import pandas as pd

from common import DATA as ROOT, RAW_CSV as CSV, fold, is_dictionary, load_raw

SEED = 13
N_DISTRACTORS = 20  # chance level of the alignment test = 1 / 21
MIN_CHARS = 20      # shorter texts share too few trigrams to judge

CEDILLA = "şŞţŢ"
COMMA = "șȘțȚ"
STRAY = "ǎǍ"
HEADER = r"EROI P[ĂA]TA[ȚT]I|[A-ZĂÂÎȘȚ]{4,} [A-ZĂÂÎȘȚ]{4,} \d"  # running page headers
INVISIBLE = "\u00a0\u200b\u200c\u200d\u2060\ufeff\u00ad"


def skeleton(text):
    """Bring Romanian and Cunia spelling closer: no diacritics, digraphs reduced."""
    text = unicodedata.normalize("NFD", text.lower())
    text = "".join(c for c in text if not unicodedata.combining(c))
    for a, b in (("tsh", "c"), ("sh", "s"), ("ts", "t"), ("dz", "z"), ("lj", "l"), ("nj", "n")):
        text = text.replace(a, b)
    return re.sub(r"[\W_]+", " ", text).strip()


def trigrams(text):
    text = f" {skeleton(text)} "
    return {text[i:i + 3] for i in range(len(text) - 2)}


def dice(a, b):
    return 2 * len(a & b) / (len(a) + len(b)) if a and b else 0.0


def quantiles(series):
    return {f"p{int(q * 100)}": round(float(series.quantile(q)), 3)
            for q in (0.01, 0.05, 0.25, 0.5, 0.75, 0.95, 0.99)}


def alignment(group, rng):
    """How often a pair looks more alike than 20 mismatched pairs of similar length."""
    g = group[(group.ron.str.len() >= MIN_CHARS) & (group.rup_cunia.str.len() >= MIN_CHARS)]
    if len(g) < 50:
        return None, None
    g = g.assign(n=g.rup_cunia.str.len()).sort_values("n", kind="stable")
    ron = [trigrams(t) for t in g.ron]
    rup = [trigrams(t) for t in g.rup_cunia]
    rows = []
    for i in range(len(g)):
        window = [j for j in range(max(0, i - 100), min(len(g), i + 101)) if j != i]
        others = [dice(ron[i], rup[j]) for j in rng.sample(window, min(N_DISTRACTORS, len(window)))]
        own = dice(ron[i], rup[i])
        rows.append((own, max(others), sum(others) / len(others)))
    res = pd.DataFrame(rows, columns=["own", "best_other", "mean_other"], index=g.index)
    summary = {
        "tested": len(g),
        "top1": round(float((res.own > res.best_other).mean()), 3),
        "below_random_mean": round(float((res.own <= res.mean_other).mean()), 3),
        "median_similarity": round(float(res.own.median()), 3),
        "median_random": round(float(res.mean_other.median()), 3),
    }
    suspects = g.assign(margin=res.own - res.best_other).nsmallest(40, "margin")
    return summary, suspects[["row_id", "source", "margin", "ron", "rup_cunia"]]


def main():
    df = load_raw()
    rng = random.Random(SEED)
    ron_fold, rup_fold = df.ron.map(fold), df.rup_cunia.map(fold)
    df = df.assign(pair=ron_fold + "\t" + rup_fold, ron_f=ron_fold, rup_f=rup_fold)
    train = df[df.split == "train"]
    train_ron, train_rup = set(train.ron_f), set(train.rup_f)

    out = {"csv_sha256": hashlib.sha256(CSV.read_bytes()).hexdigest(), "rows": len(df), "columns": [c for c in df.columns if c not in ("pair", "ron_f", "rup_f")],
           "sources": {}}
    suspects = []
    for source, g in df.groupby("source"):
        full = g[(g.ron.str.strip() != "") & (g.rup_cunia.str.strip() != "")]
        ratio = full.ron.str.len() / full.rup_cunia.str.len()
        align, sus = alignment(full, rng)
        if sus is not None:
            suspects.append(sus)
        val = g[g.split == "val"]
        out["sources"][source] = {
            "pairs": len(g),
            "split": dict(Counter(g.split)),
            "empty": int(len(g) - len(full)),
            "dup_pairs_exact": int(g.duplicated(["ron", "rup_cunia"]).sum()),
            "dup_pairs_folded": int(g.duplicated("pair").sum()),
            "ron_with_several_rup": int((full.groupby("ron_f").rup_f.nunique() > 1).sum()),
            "chars_ron": quantiles(full.ron.str.len()),
            "chars_rup": quantiles(full.rup_cunia.str.len()),
            "words_ron": quantiles(full.ron.str.split().str.len()),
            "words_rup": quantiles(full.rup_cunia.str.split().str.len()),
            "ratio_ron_over_rup": quantiles(ratio),
            "val_rows_with_a_side_in_train": int((val.ron_f.isin(train_ron) | val.rup_f.isin(train_rup)).sum()),
            "a_tilde_per_100_letters": round(100 * full.rup_cunia.str.count("[ãÃ]").sum()
                                             / full.rup_cunia.str.count(r"[^\W\d_]").sum(), 2),
            "identical_sides": int((full.ron == full.rup_cunia).sum()),
            "page_headers_ron": int(full.ron.str.contains(HEADER).sum()),
            "leading_number_ron": int(full.ron.str.match(r"\W*\d").sum()),
            "leading_number_rup": int(full.rup_cunia.str.match(r"\W*\d").sum()),
            "alignment": align,
        }
    # What candidate length-ratio filters would remove. Texts under 20 characters are exempt.
    n_ron, n_rup = df.ron.str.len(), df.rup_cunia.str.len()
    ratio, dictionary = n_ron / n_rup.clip(lower=1), is_dictionary(df)
    long_enough = pd.concat([n_ron, n_rup], axis=1).max(axis=1) >= MIN_CHARS
    out["ratio_filter"] = {}
    for low, high in ((0.5, 2.0), (0.6, 1.67), (0.67, 1.5)):
        bad = (ratio < low) | (ratio > high)
        hit = df[bad & long_enough & ~dictionary]
        out["ratio_filter"][f"{low}-{high}"] = {
            "removed_outside_dictionaries": len(hit),
            "by_source": dict(Counter(hit.source)),
            "would_remove_from_dictionaries": int((bad & dictionary).sum()),
        }
    chars = defaultdict(dict)
    for col in ("ron", "rup_cunia", "rup_diaro"):
        text = df[col]
        has = lambda alphabet: int(text.map(lambda s: any(c in alphabet for c in s)).sum())
        chars[col] = {
            "rows_not_nfc": int((text != text.map(lambda s: unicodedata.normalize("NFC", s))).sum()),
            "rows_cedilla_s_t": has(CEDILLA),
            "rows_comma_s_t": has(COMMA),
            "rows_stray_caron_a": has(STRAY),
            "rows_invisible": has(INVISIBLE),
            "rows_edge_or_double_space": int(text.map(lambda s: s != " ".join(s.split(" ")).strip() or "  " in s).sum()),
        }
    out["characters"] = chars
    out["stray_caron_a_by_source"] = dict(Counter(df[df.rup_cunia.str.contains("[ǎǍ]")].source))
    (ROOT / "stats").mkdir(exist_ok=True)
    (ROOT / "stats" / "explore.json").write_text(json.dumps(out, ensure_ascii=False, indent=2) + "\n")
    pd.concat(suspects).to_csv(ROOT / "raw" / "alignment_suspects.tsv", sep="\t", index=False)

    med = lambda q: f"{q['p5']:g} / {q['p50']:g} / {q['p95']:g}"
    print("source | pairs | empty | dup | words ron | words rup | char ratio p1 p5 p50 p95 p99 | val leak | top1 | below random")
    for s, v in sorted(out["sources"].items(), key=lambda kv: -kv[1]["pairs"]):
        r, a = v["ratio_ron_over_rup"], v["alignment"]
        print(" | ".join(map(str, [s, v["pairs"], v["empty"], f"{v['dup_pairs_exact']}/{v['dup_pairs_folded']}",
              med(v["words_ron"]), med(v["words_rup"]), " ".join(f"{r[k]:.2f}" for k in ("p1", "p5", "p50", "p95", "p99")),
              f"{v['val_rows_with_a_side_in_train']}/{v['split'].get('val', 0)}",
              a and a["top1"], a and a["below_random_mean"]])))
    print("\nsource | ã per 100 letters | identical sides | page headers | leading number ron/rup")
    for s, v in out["sources"].items():
        print(" | ".join(map(str, [s, v["a_tilde_per_100_letters"], v["identical_sides"], v["page_headers_ron"],
              f"{v['leading_number_ron']}/{v['leading_number_rup']}"])))
    print(json.dumps(out["ratio_filter"], indent=1))
    print(json.dumps(out["characters"], indent=1))
    print("caron a:", out["stray_caron_a_by_source"])


if __name__ == "__main__":
    main()
