# Mihai’s tasks: data and evaluation

Dec 21, 2026 · Mihai

Mihai owns data and evaluation: the cleaned corpus and its splits, the scoring and significance tools, the monolingual text and the Radio Romania International (RRI) crawl, and the Data and Evaluation parts of the report. The work totals 48 h from Dec 21 to the code freeze on Jan 24, 2027, at about 10 h a week, with no tasks Dec 24–26 and Dec 31–Jan 2.

Teammates wait on three handoffs:

- **Splits by Dec 23, 2026 (gate):** Maksym starts teacher training on Dec 27 and Adrian the tokenizer on Dec 28.
- **Monolingual text by Jan 4, 2027 (gate):** Maksym uses it for synthetic data.
- **Cleaned corpus v2 by Jan 9, 2027:** Adrian trains students on it.

Mihai waits on Alexandra’s timing harness (by Dec 29), Maksym’s fine-tuned teacher (\~Jan 5), Adrian’s final student (\~Jan 18) and Alexandra’s decoding sweep timings (\~Jan 19). The RRI fallback has a go/no-go on Jan 16, 2027, and final significance results are due Jan 21, 2027, ahead of the course Projects session on Jan 22, 2027.

## Summary

Twelve tasks, 48 h, in date order. “Needed by” is the date the first person who uses the output needs it.

| Task | Effort (h) | Dates | Needed by | Used by |
| --- | --- | --- | --- | --- |
| M1 Explore the corpus | 2 | Dec 21 | Dec 22, 2026 | Mihai: cleaning rules (M2) |
| M2 Cleaning pipeline | 3 | Dec 22 | Dec 23, 2026 | Mihai: splits (M3); each teammate rebuilds the clean corpus with it |
| M3 Train/dev/test splits (gate) | 3 | Dec 23 | Dec 23, 2026 | Maksym: teacher training from Dec 27; Adrian: tokenizer from Dec 28 |
| M4 Eval harness | 4 | Dec 27–28 | Dec 29, 2026 | Mihai: M5, M9, M10; Maksym and Adrian: dev scores |
| M5 Baseline on the test split | 2 | Dec 29–30 | Jan 5, 2027 | Whole team: the numbers to beat; Mihai: M7, M10 |
| M6 Monolingual text (gate) | 6 | Dec 29–Jan 4 | Jan 4, 2027 | Maksym: synthetic data |
| M7 Significance module | 4 | Jan 5–7 | Jan 11, 2027 | Mihai: M9 confidence intervals, M10 final tests |
| M8 Second-pass cleaning | 3 | Jan 7–9 | Jan 9, 2027 | Adrian: student training on cleaned v2 |
| M11 RRI crawl with metadata | 6 | Jan 10–17 | Jan 16, 2027 go/no-go | Team: fallback deliverable; Maksym: more Aromanian text |
| M9 Student evaluation and ablations | 6 | Jan 11–18 | Jan 20, 2027 | Adrian: checkpoint comparisons; Mihai: report tables |
| M10 Final tests vs baseline | 3 | Jan 18–21 | Jan 21, 2027 | Team: report results, Jan 22 session |
| M12–13 Report, slides, session prep | 6 | Jan 20–24 | Jan 22, 2027 session, Jan 24, 2027 freeze | Team: report and Projects session |
| After the freeze: hidden test set | not budgeted | TBA | TBA (exam session) | Team: final report and presentation |
| **Total** | **48** | Dec 21–Jan 24 |  |  |

Dates run Dec 2026 to Jan 2027. M6’s 6 h fall on Dec 29–30 and Jan 3–4, around the Dec 31–Jan 2 break.

## Corpus and splits (M1–M3)

The splits ship on Dec 23, 2026, the last working day before the Dec 24–26 break, because Maksym starts teacher training on Dec 27 and Adrian the tokenizer on Dec 28. The corpus is the gated Hugging Face dataset [aronlp/aromanian-romanian-MT-corpus-limited](https://huggingface.co/datasets/aronlp/aromanian-romanian-MT-corpus-limited) (CC BY-NC 4.0), file `aromanian-romanian-MT-corpus-limited.csv`.

Its columns include `ron`, `rup_cunia` and `source`. The 10 sources are `bible`, `dictionar_cuvinte`, `george_vranea`, `tom_sawyer`, `un_veac_de_poezie_aromana`, `tao_tza`, `divina_comedie`, `dictionar_expresii`, `micul_print` and `eroi_patati`.

### M1 Explore the corpus · 2 h · Dec 21

- [ ] Add `data/raw/` to `.gitignore` before the first download. All corpus text, raw or cleaned, lives there.
- [ ] Download the CSV into `data/raw/` with a personal Hugging Face token.
- [ ] Confirm that Maksym, Adrian and Alexandra each have access to the gated dataset. Splits ship as row IDs, so everyone loads the CSV themselves.
- [ ] Count pairs per `source`, and the length of `ron` and `rup_cunia` per source in characters and words.
- [ ] Find empty cells, exact duplicate pairs, and cedilla (ş, ţ) versus comma-below (ș, ț) spellings in each column.
- [ ] Tabulate the Romanian/Aromanian length ratio per source to set the M2 filter thresholds.
- [ ] List the other columns, including the DIARO spelling of the Aromanian side, which the M9 Cunia vs DIARO ablation needs.
- [ ] Note which sources look automatically aligned (the dataset card warns that some pairs are), for M8.
- [ ] Write the findings in `data/README.md`.

**Inputs:** access to the gated dataset; the baseline notebook, for its `dictionar_cuvinte` exclusion and chrF++ settings.

**Outputs:** `data/README.md` with per-source counts, length stats and issues found; `.gitignore` with `data/raw/`.

**Done when:** per-source counts and length-ratio stats are written down, and the M2 thresholds are chosen.

**Handoff:** none; feeds M2 on Dec 22.

### M2 Cleaning pipeline · 3 h · Dec 22

- [ ] Apply Unicode NFC to both columns.
- [ ] Map cedilla ş Ş ţ Ţ (U+015F, U+015E, U+0163, U+0162) to comma-below ș Ș ț Ț (U+0219, U+0218, U+021B, U+021A).
- [ ] Normalize whitespace: trim, collapse runs, turn non-breaking spaces into spaces, drop zero-width characters.
- [ ] Drop pairs with an empty side.
- [ ] Apply the length-ratio filter with the M1 thresholds, and check that it does not wipe out the dictionary sources, whose short entries have extreme ratios.
- [ ] Remove duplicate pairs on normalized text.
- [ ] Keep each pair’s original CSV row ID through every step.
- [ ] Log how many pairs each step removes, per source.
- [ ] Put the normalization in one function that M3, M6 and the hidden-test run reuse.

**Inputs:** the raw CSV in `data/raw/`; the M1 thresholds.

**Outputs:** `data/prepare_corpus.py`; `data/raw/clean_v1.tsv` (local only: row ID, `source`, `ron`, `rup_cunia`); `data/stats/clean_v1.json` with removal counts per step and source (in git).

**Done when:** one command rebuilds `clean_v1.tsv` from the CSV, a second run gives an identical file, and removal counts are logged.

**Handoff:** none; feeds M3 on Dec 23. Each teammate runs it locally.

### M3 Train/dev/test splits · 3 h · Dec 23 · gate

- [ ] Sample about 1,000 dev and 1,000 test pairs with a fixed seed, stratified by `source`, from the 9 sources other than `dictionar_cuvinte`, as the baseline notebook does.
- [ ] Set a minimum per source so the smallest texts still show up in the per-source breakdown.
- [ ] Deduplicate against train on normalized text: drop from train every pair whose normalized `ron` or `rup_cunia` side matches a dev or test sentence.
- [ ] Check that dev and test share no normalized sentence either.
- [ ] Store the splits as CSV row IDs only, because the gated CC BY-NC corpus cannot be redistributed.
- [ ] Add a loader that rebuilds each split’s text locally from the CSV and the IDs.
- [ ] Record the seed, the CSV’s SHA-256 and the counts per split and source in a manifest.
- [ ] Check that `git status` shows no corpus text, then commit the IDs and scripts.
- [ ] Post the paths and the load command to the team.

**Inputs:** `data/raw/clean_v1.tsv` (M2).

**Outputs:** `data/make_splits.py`; `data/splits/train.ids`, `data/splits/dev.ids`, `data/splits/test.ids`; `data/splits/manifest.json`.

**Done when:** dev and test hold about 1,000 pairs each, no normalized sentence overlaps train, a fresh clone plus the CSV rebuilds identical splits, and the repo holds no corpus text.

**Handoff:** Maksym (teacher training from Dec 27) and Adrian (tokenizer from Dec 28), by Dec 23, 2026.

Open question: do the `dictionar_cuvinte` word pairs stay in train? The plan only leaves them out of dev and test.

## Eval harness and baseline (M4–M5)

Every score in the project comes from one script, `eval/score.py`, ready by Dec 28, 2026. The baseline’s test-split numbers follow by Dec 30, 2026 as the target to beat.

### M4 Eval harness · 4 h · Dec 27–28

- [ ] Write `eval/score.py`: takes a hypothesis file, a split and a direction (ron→rup or rup→ron), writes scores.
- [ ] Compute chrF++ with sacreBLEU’s CHRF and `word_order=2`, as the baseline notebook does, plus BLEU.
- [ ] Store each metric’s sacreBLEU signature with its score.
- [ ] Score Aromanian output against `rup_cunia` by default, as the baseline notebook scores Cunia, with a DIARO reference option for M9.
- [ ] Break scores down by `source`, using the split’s row IDs.
- [ ] Write one JSON per run: system, split, direction, sentence count, scores, signatures, per-source scores, git commit.
- [ ] Keep the hypothesis file next to its JSON, so M7 can pair two systems sentence by sentence.
- [ ] Add BERTScore as an extra column: the plan tracks it in case the final metric changes.
- [ ] Test it: references scored against themselves give 100 on both metrics, and a small fixture in `eval/tests/` gives known scores.
- [ ] Document usage in `eval/README.md`.

**Inputs:** dev and test IDs (M3); hypothesis files from any system.

**Outputs:** `eval/score.py`, `eval/README.md`, `eval/tests/`; per run, `results/<system>/<split>.<direction>.json` and `results/<system>/<split>.<direction>.hyp`.

**Done when:** one command scores a hypothesis file in either direction and writes JSON with both signatures and a per-source table, and the self-score test passes.

**Handoff:** Maksym and Adrian, for teacher and student dev scores, by Dec 28, 2026.

### M5 Re-measure the baseline on the test split · 2 h · Dec 29–30

- [ ] Convert [aronlp/NLLB-rup-ron-eng](https://huggingface.co/aronlp/NLLB-rup-ron-eng) to CTranslate2 with int8 quantization.
- [ ] Translate the test split in both directions with beam 4, `max_batch_size` 16 and all CPU cores, using the baseline notebook’s language codes.
- [ ] Time it with Alexandra’s timing harness: one warm-up sentence, then translation time only, without model loading.
- [ ] Record the plan’s speed numbers: total time, ms per sentence, sentences and tokens per second (NLLB tokenizer), median of five runs.
- [ ] Save per-sentence or per-batch times for the M7 speed test.
- [ ] Score both directions with `eval/score.py`.
- [ ] Note the CPU model, core count and library versions with the results.
- [ ] Add the caveat to the results note: the checkpoint was trained on the whole corpus, so it has seen every test sentence, and a student win on this split is conservative.

**Inputs:** test IDs (M3); `eval/score.py` (M4); Alexandra’s timing harness, by Dec 29.

**Outputs:** `results/baseline/test.ron-rup.json` and `results/baseline/test.rup-ron.json`, with hypotheses and timings beside them. The converted model stays outside git, in `models/baseline-ct2-int8/`.

**Done when:** chrF++, BLEU and translation time are recorded for both directions on the test split, with signatures and hardware noted.

**Handoff:** the whole team, as the numbers to beat, by Dec 30, 2026.

## Monolingual text and RRI crawl (M6, M11)

Monolingual text reaches Maksym by Jan 4, 2027 for synthetic data. The full RRI crawl follows Jan 10–17 as the instructor’s listed fallback deliverable, with a go/no-go on Jan 16, 2027.

### M6 Monolingual text · 6 h · Dec 29–Jan 4 · gate

Work days are Dec 29–30 and Jan 3–4; Dec 31–Jan 2 is a break.

- [ ] Agree with Maksym on the sentence count per language and the file format.
- [ ] Romanian: extract article text from the Romanian Wikipedia dump and from one news source whose terms allow it.
- [ ] Aromanian: extract article text from the Aromanian Wikipedia (roa-rup) dump.
- [ ] Aromanian: pull article text from the RRI Aromanian service. The full crawl with metadata is M11.
- [ ] Note each source’s spelling standard, since Aromanian Wikipedia and RRI may not use Cunia.
- [ ] Clean with the M2 normalization, split into sentences, deduplicate.
- [ ] Drop every sentence whose normalized text matches a dev or test sentence, so synthetic data cannot leak the test split.
- [ ] Follow robots.txt and rate limits on RRI and news sites.
- [ ] Record each source’s license or terms, and sentence and word counts per source.

**Inputs:** the M2 normalization; dev and test IDs (M3); target counts from Maksym.

**Outputs:** `data/collect_mono.py`; `data/raw/mono/ron.txt` and `data/raw/mono/rup.txt` (local); `data/stats/mono.json` with counts, sources and licenses (in git).

**Done when:** deduplicated Romanian and Aromanian sentence files exist, with counts and licenses per source and no overlap with dev or test.

**Handoff:** Maksym, for synthetic data, by Jan 4, 2027.

### M11 RRI crawl with metadata · 6 h · Jan 10–17

- [ ] Crawl the RRI Aromanian service archive politely: follow robots.txt, wait between requests, cache pages so reruns do not refetch.
- [ ] Keep metadata per article: URL, title, publication date, section, author if shown, crawl time.
- [ ] Extract text, normalize with the M2 function, split into sentences, deduplicate against M6.
- [ ] Store one article per line in JSONL.
- [ ] Write a datasheet: what was crawled, date range, counts, spelling standard, terms of use, and whether the text or only URLs and scripts can be shared.
- [ ] Prepare the Jan 16 go/no-go: does the best student so far (M9) beat the baseline on both chrF++ and speed, the plan’s win criterion?
- [ ] If it falls short, finish the crawl as the team’s deliverable; if it wins, ship the crawl as an extra dataset.

**Inputs:** the M6 RRI pull; M9’s early student scores; the M2 normalization.

**Outputs:** `data/crawl_rri.py`; `data/raw/rri/articles.jsonl` (local); `data/rri_datasheet.md` (in git).

**Done when:** every crawled article has its metadata, the datasheet is written, and the counts are known.

**Handoff:** the team, for the go/no-go on Jan 16, 2027; the finished crawl by Jan 17, 2027, also to Maksym if more Aromanian text helps.

## Significance testing (M7, M10)

The plan claims a win only when chrF++ and speed are both significantly better than the baseline’s (p<0.05) on the test split, in each direction. M7 builds the tests by Jan 7, 2027, and M10 runs them on the final student by Jan 21, 2027.

### M7 Significance module · 4 h · Jan 5–7

- [ ] Write `eval/significance.py`: takes the baseline’s and a candidate’s hypothesis files for the same test sentences and direction.
- [ ] Quality: sacreBLEU’s paired approximate randomization, 10,000 trials, for chrF++ (`word_order=2`) and BLEU.
- [ ] Quality: 95% confidence intervals from sacreBLEU’s paired bootstrap resampling.
- [ ] Speed: a paired permutation test on per-sentence times, flipping the sign of each baseline-minus-candidate difference at random.
- [ ] Call a difference significant at p<0.05, and report the p-value and confidence interval beside it.
- [ ] Write JSON plus a LaTeX table row per comparison.
- [ ] Test it: the baseline against itself shows no significant difference; the baseline against a copy with every tenth output blanked gives p<0.05.

**Inputs:** hypothesis files and timings in `results/` (M4, M5); per-sentence times from Alexandra’s harness.

**Outputs:** `eval/significance.py`; per comparison, `results/significance/<system>-vs-baseline.<direction>.json`.

**Done when:** one command takes two systems’ outputs and timings and prints p-values, confidence intervals and a verdict per metric, and both self-tests pass.

**Handoff:** Maksym and Adrian can compare checkpoints with it from Jan 7, 2027; Mihai uses it in M9 and M10.

Open question for Alexandra: with `max_batch_size` 16, a sentence has no time of its own. Should the speed test pair per-batch times, or time sentences one at a time?

### M10 Final tests vs baseline · 3 h · Jan 18–21

- [ ] Take Adrian’s final student (\~Jan 18) as a CTranslate2 int8 model.
- [ ] Take the decoding settings from Alexandra’s sweep timings (\~Jan 19): greedy, beam 2 or beam 4.
- [ ] Translate the test split in both directions through Alexandra’s timing harness.
- [ ] Rerun the baseline timing on the same machine if M5 ran on a different one, so times pair fairly.
- [ ] Run `eval/significance.py`, student vs baseline, for chrF++, BLEU and time, in ron→rup and rup→ron.
- [ ] Build the results table: per direction, chrF++ and BLEU with 95% confidence intervals and p-values, then time and speed-up with its p-value.
- [ ] Write a one-line verdict per direction against the win criterion.
- [ ] Restate under the table that the baseline has seen every test sentence, so a win is conservative.

**Inputs:** the final student (Adrian, \~Jan 18); sweep timings (Alexandra, \~Jan 19); baseline outputs and timings (M5); `eval/significance.py` (M7).

**Outputs:** `results/final/` with one JSON per direction; `results/final/table.tex` for the report.

**Done when:** p-values and confidence intervals for chrF++, BLEU and time are in the results table for both directions, each with a verdict.

**Handoff:** the team, for the report and the Projects session, by Jan 21, 2027.

## Second-pass cleaning (M8)

Cleaned v2 reaches Adrian by Jan 9, 2027. It drops the training pairs that Maksym’s fine-tuned teacher (ready \~Jan 5) scores as misaligned; the dataset card warns that some pairs were aligned automatically.

### M8 Drop misaligned pairs · 3 h · Jan 7–9

- [ ] Agree with Maksym on who runs the scoring pass on a GPU, and on the score: the teacher’s length-normalized log-probability of each reference, in both directions.
- [ ] Get one score per train pair and direction, keyed by row ID.
- [ ] Read the lowest-scoring pairs of each source by hand to pick a cut-off, global or per source.
- [ ] Check the cut-off against the M1 notes on automatically aligned sources.
- [ ] Filter train only: dev and test stay fixed so scores stay comparable.
- [ ] Write cleaned v2 as train row IDs, and log removals per source.
- [ ] Keep a sample of dropped pairs locally, and record the cut-off and why it was chosen.

**Inputs:** Maksym’s teacher (\~Jan 5) or its per-pair scores; `data/splits/train.ids` (M3).

**Outputs:** `data/filter_misaligned.py`; `data/splits/train_v2.ids`; `data/stats/clean_v2.json` with the cut-off and removals per source.

**Done when:** v2 train IDs exist, the cut-off and removals per source are logged, and dev and test are unchanged.

**Handoff:** Adrian, for student training, by Jan 9, 2027.

## Student evaluation and ablations (M9)

M9 turns student checkpoints into the per-source and ablation tables the report needs, Jan 11–18, and supplies the numbers for the go/no-go on Jan 16, 2027.

### M9 Student evaluation and ablations · 6 h · Jan 11–18

- [ ] Agree with Adrian on where checkpoints and hypothesis files land and how they are named.
- [ ] Score every checkpoint on dev for selection, and score test only for the systems the report shows.
- [ ] Build per-source tables for each reported system, in both directions.
- [ ] Run the six ablations below, with M7 confidence intervals on each difference.
- [ ] Give the team the best student’s numbers against the baseline for the go/no-go on Jan 16, 2027.
- [ ] Generate the report tables from `results/` with a script, so no number is retyped.

| Ablation | Compared | Systems from |
| --- | --- | --- |
| Teacher size | Students distilled from the 1.3B vs the 3.3B teacher | Maksym, Adrian |
| Distillation | Student trained with vs without teacher outputs | Adrian |
| Student size | \~11M vs \~35M vs \~52M parameters | Adrian |
| Search | Greedy vs beam | Alexandra (decoding sweep) |
| Precision | int8 vs fp32 | Alexandra |
| Spelling | Cunia vs DIARO output | Adrian, with Mihai’s DIARO references |

**Inputs:** checkpoints and hypotheses (Adrian); teacher outputs (Maksym); sweep timings (Alexandra); `eval/score.py` (M4); `eval/significance.py` (M7).

**Outputs:** one JSON per run in `results/<system>/`; `eval/make_tables.py`; `results/tables/per_source.tex` and `results/tables/ablations.tex`.

**Done when:** each ablation has chrF++ and BLEU in both directions with confidence intervals, and every reported system has a per-source table.

**Handoff:** Adrian gets checkpoint comparisons as they come, ahead of the final student \~Jan 18. The team gets the go/no-go numbers by Jan 16, 2027 and the report tables by Jan 18, 2027.

## Report, slides and Jan 22 session (M12–13)

Mihai writes the report’s Data and Evaluation sections, its results tables and Mihai’s own slides between Jan 20 and the code freeze on Jan 24, 2027, with the course Projects session on Jan 22, 2027.

### M12–13 Report sections, slides, session prep · 6 h · Jan 20–24

- [ ] Data section: corpus and sources, cleaning steps with the pairs each removed (M2, M8), splits and the row-ID release, monolingual and RRI text with counts and licenses.
- [ ] Evaluation section: chrF++ (`word_order=2`) and BLEU with their sacreBLEU signatures; the baseline’s timing setup (beam 4, `max_batch_size` 16, all cores, one warm-up sentence, median of five runs) and the student’s decoding settings; the significance tests; the conservative-baseline caveat.
- [ ] Results tables from `results/tables/` and `results/final/table.tex`: final student vs baseline, per source, ablations.
- [ ] Check every number in the report against its JSON in `results/`.
- [ ] Slides on the data, the evaluation protocol and the results, in the team deck.
- [ ] Prepare for the Jan 22 session: rehearse, and have answers ready on test leakage, the baseline caveat and the significance tests.
- [ ] Before the freeze, check with Alexandra that the `data/` and `eval/` scripts run from a fresh clone with only a personal Hugging Face token.
- [ ] Update `data/README.md` and `eval/README.md` for the release.

**Inputs:** M9 tables; M10 results; the team’s report draft and slide deck.

**Outputs:** the Data and Evaluation sections and results tables in the report; Mihai’s slides in the team deck.

**Done when:** the sections and tables are in the report with numbers matching `results/`, the slides are in the deck, and the scripts run from a fresh clone.

**Handoff:** the team gets the slides by Jan 22, 2027 and the report sections by Jan 24, 2027.

## After the freeze (dates TBA)

When the instructor releases the hidden test set in the exam session, Mihai runs the frozen harness and significance tests on it and updates the report and slides. This work is outside the 48 h budget.

- [ ] Get the hidden test set and check its format and directions.
- [ ] Apply the M2 normalization only if the instructor’s scoring does the same, and never filter or deduplicate it.
- [ ] Translate it with the frozen final student and with the baseline, using the M10 settings, in the CPU-only Colab notebook.
- [ ] Score with `eval/score.py` and test with `eval/significance.py`, both unchanged since the freeze.
- [ ] Add the hidden-test numbers to the report’s results tables and to the slides.
- [ ] Note any gap between hidden-test results and test-split results.

**Inputs:** the hidden test set (instructor, date TBA); the frozen student, baseline and scripts.

**Outputs:** `results/hidden/` with one JSON per direction; updated report tables and slides.

**Done when:** hidden-test chrF++, BLEU, time and significance are in the report and slides.

**Handoff:** the team, before the presentation (date TBA, exam session).
