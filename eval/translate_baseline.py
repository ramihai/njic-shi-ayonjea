"""Translate dev or test with the baseline, using the settings of its notebook.

Usage: python eval/translate_baseline.py --split dev --direction ron-rup
Needs  pip install -r eval/requirements-baseline.txt. The first run downloads the
       model (2.5 GB) and converts it to models/baseline-ct2-int8/ (local only).
Writes results/baseline/<split>.<direction>.hyp (local only). Score it with eval/score.py.

This is for translation quality only. It uses several workers to finish sooner, so
don't take speed numbers from it.
"""
import argparse
import sys
import time
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT / "data"))
from load_splits import load_split  # noqa: E402

MODEL_ID = "aronlp/NLLB-rup-ron-eng"
REVISION = "e395a195709952ff504f87ec0bf0a6fd251563ff"
MODEL_DIR = ROOT / "models" / "baseline-ct2-int8"
TOKENIZER_FILES = ["tokenizer_config.json", "special_tokens_map.json", "sentencepiece.bpe.model", "added_tokens.json"]
LANGS = {"ron": "ron_Latn", "rup": "rup_Latn"}
COLUMNS = {"ron": "ron", "rup": "rup_cunia"}


def convert_model():
    import ctranslate2
    from huggingface_hub import snapshot_download
    path = snapshot_download(MODEL_ID, revision=REVISION)
    converter = ctranslate2.converters.TransformersConverter(path, copy_files=TOKENIZER_FILES)
    converter.convert(str(MODEL_DIR), quantization="int8", force=True)


class Baseline:
    def __init__(self, workers=2, threads=4):
        import ctranslate2
        from transformers import AutoTokenizer
        if not (MODEL_DIR / "model.bin").exists():
            convert_model()
        self.tokenizer = AutoTokenizer.from_pretrained(MODEL_DIR)
        self.model = ctranslate2.Translator(str(MODEL_DIR), device="cpu", compute_type="int8",
                                            inter_threads=workers, intra_threads=threads)

    def tokens(self, texts, lang):
        """Tokens with the language code in front and </s> at the end, as the model expects."""
        self.tokenizer.src_lang = LANGS[lang]
        return [self.tokenizer.convert_ids_to_tokens(self.tokenizer.encode(t)) for t in texts]

    def translate(self, texts, source, target):
        results = self.model.translate_batch(self.tokens(texts, source), target_prefix=[[LANGS[target]]] * len(texts),
                                             beam_size=4, max_batch_size=16, max_decoding_length=256)
        ids = [self.tokenizer.convert_tokens_to_ids(r.hypotheses[0][1:]) for r in results]
        return [" ".join(self.tokenizer.decode(i, skip_special_tokens=True).split("\n")) for i in ids]


def main():
    parser = argparse.ArgumentParser(description="Translate dev or test with the baseline.")
    parser.add_argument("--split", choices=("dev", "test"), required=True)
    parser.add_argument("--direction", choices=("ron-rup", "rup-ron"), required=True)
    args = parser.parse_args()
    source, target = args.direction.split("-")
    texts = load_split(args.split)[COLUMNS[source]].tolist()
    baseline = Baseline()
    start = time.perf_counter()
    hyps = baseline.translate(texts, source, target)
    out = ROOT / "results" / "baseline" / f"{args.split}.{args.direction}.hyp"
    out.parent.mkdir(parents=True, exist_ok=True)
    out.write_text("".join(f"{t}\n" for t in hyps), encoding="utf-8")
    print(f"{len(hyps)} translations in {time.perf_counter() - start:.0f} s -> {out}")


if __name__ == "__main__":
    main()
