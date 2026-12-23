"""Score one system's translations of dev or test.

Usage: python eval/score.py HYP --system NAME --split dev --direction ron-rup
HYP has one translation per line, in the order of data/raw/splits/<split>.*

Writes results/<system>/<split>.<direction>.json   scores, no text (safe to commit)
       results/<system>/<split>.<direction>.hyp    copy of HYP (local only)

eval/README.md explains the options, the reasons are in decisions.md.
"""
import argparse
import hashlib
import json
import re
import subprocess
import sys
from pathlib import Path

import pandas as pd
from sacrebleu.metrics import BLEU, CHRF

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT / "data"))
from common import load_raw, normalize  # noqa: E402
from load_splits import SPLITS, load_split  # noqa: E402
from prepare_corpus import PAGED_SOURCES, strip_page_furniture  # noqa: E402

DIRECTIONS = ("ron-rup", "rup-ron")
BERT_MODEL = "bert-base-multilingual-cased"


def metrics():
    """chrF++ and BLEU with the settings of the baseline's notebook."""
    return {"chrf++": CHRF(word_order=2), "bleu": BLEU()}


def score(hyps, refs):
    """Corpus scores and signatures for two lists of sentences, compared exactly as given."""
    scores, signatures = {}, {}
    for name, metric in metrics().items():
        scores[name] = round(metric.corpus_score(hyps, [refs]).score, 2)
        signatures[name] = str(metric.get_signature())  # complete only after scoring
    return scores, signatures


def bertscore(hyps, refs):
    """BERTScore F1 of each sentence, 0 to 100, and its signature."""
    try:
        import bert_score
    except ImportError:
        raise SystemExit("--bertscore needs one more package: pip install bert-score")
    # An empty output scores 0. bert-score 0.3.13 crashes on one with transformers 5, so none are passed on.
    rows = [i for i, t in enumerate(hyps) if t]
    if not rows:
        return [0.0] * len(hyps), None
    (_, _, f1), signature = bert_score.score([hyps[i] for i in rows], [refs[i] for i in rows],
                                             model_type=BERT_MODEL, return_hash=True)
    scores = dict(zip(rows, f1.tolist()))
    return [100 * scores.get(i, 0.0) for i in range(len(hyps))], signature


def evaluate(hyps, refs, groups, lang, with_bertscore=False):
    """Score hyps against refs, overall and per group.

    lang names the spelling of both sides for normalize(). groups maps a kind of group,
    such as "by_source", to the group of each sentence, or None to leave it out.
    """
    fixed_hyps = [normalize(t, lang) for t in hyps]
    fixed_refs = [normalize(t, lang) for t in refs]
    scores, signatures = score(fixed_hyps, fixed_refs)
    as_is, _ = score(hyps, refs)
    if with_bertscore:
        f1, signatures["bertscore"] = bertscore(fixed_hyps, fixed_refs)
        scores["bertscore"] = round(sum(f1) / len(f1), 2)

    result = {"sentences": len(hyps), "empty_outputs": sum(not t for t in fixed_hyps),
              "scores": scores, "scores_without_repair": as_is, "signatures": signatures}
    for kind, labels in groups.items():
        result[kind] = {}
        for label in sorted({x for x in labels if x is not None}):
            rows = [i for i, x in enumerate(labels) if x == label]
            part, _ = score([fixed_hyps[i] for i in rows], [fixed_refs[i] for i in rows])
            if with_bertscore:
                part["bertscore"] = round(sum(f1[i] for i in rows) / len(rows), 2)
            result[kind][label] = {"sentences": len(rows), **part}
    return result


def diaro_references(split):
    """The DIARO spelling of a split's Aromanian side, cleaned like the Cunia one."""
    raw = load_raw().set_index("row_id").loc[split.row_id]
    rows = pd.DataFrame({"ron": [normalize(t, "ron") for t in raw.ron],
                         "rup_cunia": [normalize(t, "rup_diaro") for t in raw.rup_diaro]})
    paged = raw.source.isin(PAGED_SOURCES).to_numpy()
    rows.loc[paged, ["ron", "rup_cunia"]] = rows[paged].apply(strip_page_furniture, axis=1)
    return rows.rup_cunia.tolist()


def read_hypotheses(path, expected):
    lines = Path(path).read_text(encoding="utf-8-sig").split("\n")  # not splitlines(): it also splits on U+2028
    if lines[-1] == "":
        lines.pop()
    if len(lines) != expected:
        raise SystemExit(f"{path} has {len(lines)} lines, the split has {expected}. "
                         "It needs exactly one line per sentence, empty where the system gave no output.")
    return [line.rstrip("\r") for line in lines]


def git_commit():
    """The current commit, marked if the scoring or data code differs from it."""
    git = lambda *args: subprocess.run(["git", "-C", str(ROOT), *args], capture_output=True, text=True).stdout.strip()
    changed = git("status", "--porcelain", "--", "eval", "data")
    return git("rev-parse", "HEAD") + ("+uncommitted" if changed else "")


def show(result):
    names = list(result["scores"])
    line = lambda label, n, s: f"  {label:28}{n:>6}" + "".join(f"{s[m]:>11.2f}" for m in names)
    print(f"  {'':28}{'pairs':>6}" + "".join(f"{m:>11}" for m in names))
    print(line("ALL", result["sentences"], result["scores"]))
    for kind in ("by_origin", "by_source"):
        for label, part in result[kind].items():
            print(line(label, part["sentences"], part))
    print("  without encoding repair: " + ", ".join(f"{m} {v:.2f}" for m, v in result["scores_without_repair"].items()))
    if result["empty_outputs"]:
        print(f"  warning: {result['empty_outputs']} empty outputs")


def main():
    parser = argparse.ArgumentParser(description="Score one system's translations of dev or test.")
    parser.add_argument("hyp", help="file with one translation per line")
    parser.add_argument("--system", required=True, help="name of the results folder, e.g. baseline or student-s")
    parser.add_argument("--split", choices=("dev", "test"), required=True)
    parser.add_argument("--direction", choices=DIRECTIONS, required=True)
    parser.add_argument("--reference", choices=("cunia", "diaro"), default="cunia",
                        help="spelling of the Aromanian reference (default: cunia)")
    parser.add_argument("--bertscore", action="store_true", help="add BERTScore (needs the bert-score package)")
    parser.add_argument("--results", type=Path, default=ROOT / "results")
    args = parser.parse_args()
    if not re.fullmatch(r"[A-Za-z0-9][\w.-]*", args.system):
        parser.error("--system can only contain letters, digits, dots, dashes and underscores")
    if args.reference == "diaro" and args.direction != "ron-rup":
        parser.error("--reference diaro only applies to ron-rup, where the output is Aromanian")

    split = load_split(args.split)
    hyps = read_hypotheses(args.hyp, len(split))
    if args.direction == "rup-ron":
        lang, refs = "ron", split.ron.tolist()
    elif args.reference == "cunia":
        lang, refs = "rup", split.rup_cunia.tolist()
    else:
        lang, refs = "rup_diaro", diaro_references(split)
    groups = {"by_origin": ["authors_val" if s == "val" else None for s in split.authors_split],
              "by_source": split.source.tolist()}

    out = args.results / args.system
    out.mkdir(parents=True, exist_ok=True)
    name = f"{args.split}.{args.direction}" + (".diaro" if args.reference == "diaro" else "")
    text = "".join(f"{t}\n" for t in hyps).encode()
    result = {"system": args.system, "split": args.split, "direction": args.direction,
              "reference": lang if lang == "ron" else f"rup_{args.reference}",
              **evaluate(hyps, refs, groups, lang, args.bertscore),
              "hyp_sha256": hashlib.sha256(text).hexdigest(),
              "split_sha256": hashlib.sha256((SPLITS / f"{args.split}.ids").read_bytes()).hexdigest(),
              "git_commit": git_commit()}
    (out / f"{name}.hyp").write_bytes(text)
    (out / f"{name}.json").write_text(json.dumps(result, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
    print(f"{args.system}, {args.split}, {args.direction}")
    show(result)
    print(f"  -> {out / name}.json, .hyp")


if __name__ == "__main__":
    main()
