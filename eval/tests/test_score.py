"""Tests for eval/score.py. Run from the repo root: python -m pytest eval/tests

The sentences here are made up, not from the corpus. The tests that need the corpus
are skipped if it has not been downloaded.
"""
import json
import math
import subprocess
import sys
from collections import Counter
from pathlib import Path

import pytest

ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT / "eval"))
import score as harness  # noqa: E402
from common import RAW_CSV  # noqa: E402

REFS = ["Fata citește o carte veche în grădină.",
        "Mâine plecăm devreme la munte.",
        "Nu știu unde am pus cheile."]
HYPS = ["Fata citește o carte în grădină.",
        "Mâine mergem la munte devreme.",
        "Nu știu unde sunt cheile mele."]
NO_GROUPS = {}
needs_corpus = pytest.mark.skipif(not RAW_CSV.exists(), reason="the corpus is not downloaded")


def chrf_by_hand(hyps, refs, word_order=2, char_order=6, beta=2):
    """chrF++ written from its definition (Popović 2017), to check sacreBLEU's settings."""
    def words(text):
        out = []
        for w in text.split():  # punctuation at a word's edge counts as its own word
            if len(w) > 1 and w[-1] in ".,?!":
                out += [w[:-1], w[-1]]
            else:
                out.append(w)
        return out

    grams = lambda seq, n: Counter(tuple(seq[i:i + n]) for i in range(len(seq) - n + 1))
    units = [(lambda t: t.replace(" ", ""), n) for n in range(1, char_order + 1)]
    units += [(words, n) for n in range(1, word_order + 1)]
    f_scores = []
    for split, n in units:
        match = in_hyp = in_ref = 0
        for h, r in zip(hyps, refs):
            gh, gr = grams(split(h), n), grams(split(r), n)
            match += sum((gh & gr).values())
            in_hyp += sum(gh.values())
            in_ref += sum(gr.values())
        p, r = match / in_hyp, match / in_ref
        f_scores.append((1 + beta**2) * p * r / (beta**2 * p + r) if p + r else 0.0)
    return 100 * sum(f_scores) / len(f_scores)


def bleu_by_hand(hyps, refs):
    """BLEU-4 from its definition, for sentences whose only punctuation is a final full stop."""
    tokens = lambda t: t.replace(".", " .").split()
    logs, len_h, len_r = [], 0, 0
    for n in range(1, 5):
        match = total = 0
        for h, r in zip(hyps, refs):
            gh, gr = [Counter(tuple(x[i:i + n]) for i in range(len(x) - n + 1)) for x in (tokens(h), tokens(r))]
            match += sum((gh & gr).values())
            total += sum(gh.values())
        logs.append(math.log(match / total))
    len_h, len_r = sum(len(tokens(h)) for h in hyps), sum(len(tokens(r)) for r in refs)
    return 100 * min(1, math.exp(1 - len_r / len_h)) * math.exp(sum(logs) / 4)


def test_scores_match_the_definitions():
    scores, _ = harness.score(HYPS, REFS)
    assert scores["chrf++"] == pytest.approx(chrf_by_hand(HYPS, REFS), abs=0.01)
    assert scores["bleu"] == pytest.approx(bleu_by_hand(HYPS, REFS), abs=0.01)


def test_scores_match_the_baseline_notebook_calls():
    import sacrebleu
    scores, signatures = harness.score(HYPS, REFS)
    assert scores["bleu"] == round(sacrebleu.corpus_bleu(HYPS, [REFS]).score, 2)
    assert scores["chrf++"] == round(sacrebleu.corpus_chrf(HYPS, [REFS], word_order=2).score, 2)
    assert "nw:2" in signatures["chrf++"] and "tok:13a" in signatures["bleu"]


def test_known_scores():
    """Fixed values: if a library update changes them, old and new results can't be compared."""
    scores, _ = harness.score(HYPS, REFS)
    assert scores == {"chrf++": 63.95, "bleu": 30.37}


def test_lookalike_letters_are_repaired():
    old_letters = [t.replace("ș", "ş").replace("ț", "ţ") for t in REFS]
    result = harness.evaluate(old_letters, REFS, NO_GROUPS, "ron")
    assert result["scores"] == {"chrf++": 100.0, "bleu": 100.0}
    assert result["scores_without_repair"]["chrf++"] < 95


def test_repair_does_not_hide_wrong_letters():
    no_diacritics = [t.replace("ă", "a").replace("ș", "s") for t in REFS]
    assert harness.evaluate(no_diacritics, REFS, NO_GROUPS, "ron")["scores"]["chrf++"] < 95
    # Cunia output does not become DIARO by itself.
    assert harness.evaluate(["cãtrã casã"], ["cătră casă"], NO_GROUPS, "rup_diaro")["scores"]["chrf++"] < 95


def test_groups_hold_the_right_sentences():
    groups = {"by_source": ["b", "a", "b"], "by_origin": [None, "authors_val", None]}
    result = harness.evaluate([REFS[0], HYPS[1], REFS[2]], REFS, groups, "ron")
    assert list(result["by_source"]) == ["a", "b"]
    assert result["by_source"]["b"] == {"sentences": 2, "chrf++": 100.0, "bleu": 100.0}
    assert result["by_source"]["a"]["sentences"] == 1 and result["by_source"]["a"]["chrf++"] < 100
    assert result["by_origin"] == {"authors_val": result["by_source"]["a"]}


def test_empty_outputs_are_counted():
    result = harness.evaluate([REFS[0], "", " "], REFS, NO_GROUPS, "ron")
    assert result["empty_outputs"] == 2 and result["scores"]["chrf++"] < 80


def test_hypothesis_files(tmp_path):
    f = tmp_path / "x.hyp"
    f.write_bytes("unu\r\n\r\nt\u2028rei\r\n".encode())
    assert harness.read_hypotheses(f, 3) == ["unu", "", "t\u2028rei"]
    f.write_text("unu\ndoi", encoding="utf-8")  # no newline at the end
    assert harness.read_hypotheses(f, 2) == ["unu", "doi"]
    with pytest.raises(SystemExit, match="has 2 lines, the split has 3"):
        harness.read_hypotheses(f, 3)


def run(*args):
    return subprocess.run([sys.executable, str(ROOT / "eval" / "score.py"), *map(str, args)],
                          capture_output=True, text=True)


@needs_corpus
@pytest.mark.parametrize("split", ["dev", "test"])
@pytest.mark.parametrize("direction", ["ron-rup", "rup-ron"])
def test_references_score_100(split, direction, tmp_path):
    part = harness.load_split(split)
    refs = part.rup_cunia if direction == "ron-rup" else part.ron
    hyp = tmp_path / "refs.txt"
    hyp.write_text("".join(f"{t}\n" for t in refs), encoding="utf-8")
    done = run(hyp, "--system", "self", "--split", split, "--direction", direction, "--results", tmp_path)
    assert done.returncode == 0, done.stderr
    result = json.loads((tmp_path / "self" / f"{split}.{direction}.json").read_text())
    assert result["scores"] == result["scores_without_repair"] == {"chrf++": 100.0, "bleu": 100.0}
    assert all(v["chrf++"] == v["bleu"] == 100.0 for v in result["by_source"].values())
    assert sum(v["sentences"] for v in result["by_source"].values()) == result["sentences"] == len(part)
    assert (tmp_path / "self" / f"{split}.{direction}.hyp").read_bytes() == hyp.read_bytes()


@needs_corpus
def test_results_hold_no_corpus_text(tmp_path):
    part = harness.load_split("dev")
    hyp = tmp_path / "copy.txt"
    hyp.write_text("".join(f"{t}\n" for t in part.ron), encoding="utf-8")
    assert run(hyp, "--system", "copy", "--split", "dev", "--direction", "ron-rup", "--results", tmp_path).returncode == 0
    saved = (tmp_path / "copy" / "dev.ron-rup.json").read_text(encoding="utf-8")
    assert not any(t in saved for t in [*part.ron, *part.rup_cunia] if len(t) > 15)


@needs_corpus
def test_diaro_references():
    part = harness.load_split("dev")
    diaro = harness.diaro_references(part)
    assert len(diaro) == len(part) and all(diaro)
    assert not any("ã" in t or "ş" in t for t in diaro)
    assert harness.evaluate(diaro, diaro, NO_GROUPS, "rup_diaro")["scores"]["chrf++"] == 100.0
    # The same sentence in two spellings has the same numbers in it.
    digits = lambda t: "".join(c for c in t if c.isdigit())
    assert [digits(t) for t in diaro] == [digits(t) for t in part.rup_cunia]


def test_wrong_arguments_are_refused(tmp_path):
    f = tmp_path / "x.hyp"
    f.write_text("unu\n")
    common = ("--split", "dev", "--results", tmp_path)
    assert run(f, "--system", "../up", "--direction", "ron-rup", *common).returncode != 0
    assert run(f, "--system", "x", "--direction", "rup-ron", "--reference", "diaro", *common).returncode != 0
    assert not (tmp_path / "x").exists()


def test_bertscore():
    pytest.importorskip("bert_score")
    result = harness.evaluate([REFS[0], HYPS[1], ""], REFS, {"by_source": ["a", "b", "c"]}, "ron", with_bertscore=True)
    parts = {k: v["bertscore"] for k, v in result["by_source"].items()}
    assert parts["a"] == pytest.approx(100, abs=0.01) and 50 < parts["b"] < 100 and parts["c"] == 0
    assert result["scores"]["bertscore"] == pytest.approx(sum(parts.values()) / 3, abs=0.02)
    assert "bert-base-multilingual-cased" in result["signatures"]["bertscore"]
