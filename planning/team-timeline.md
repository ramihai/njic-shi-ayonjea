# Team timeline: Njic shi ayonjea

Dec 21, 2026 · Mihai

## Summary

The code freezes on Jan 24, 2027, the last day of the semester. The critical path passes through every member: Mihai’s data splits, Maksym’s teacher and synthetic data, Adrian’s students, Alexandra’s notebook and timings, then Mihai’s significance tests.

- Two early handoffs gate everyone else: the data splits by Dec 23 and the monolingual text by Jan 4.
- No tasks fall on Dec 24–26 or Dec 31–Jan 2. GPU training may still run unattended over those days.
- The Jan 22 Projects session is the last class before the freeze. The hidden test set and the presentation date are still to be announced.

## At a glance

*Chart: Two early data handoffs gate the path to the code freeze (team timeline · 4 people, 24 tasks, 5 milestones)*

The chart is in [team-timeline.pdf](team-timeline.pdf), page 2.

Mihai’s lane carries the early gates. Maksym’s teacher and Adrian’s students fill the long middle, and Alexandra’s notebook closes the run to the freeze.

## Dependencies

*Diagram: One chain sets the pace: a slip on it moves the code freeze (dependencies · critical path of 7 steps, 7 inputs)*

The diagram is in [team-timeline.pdf](team-timeline.pdf), page 3.

Every arrow into the centre column has to arrive on time. Mihai’s inputs feed the first half of the chain, and his significance tests close it.

## Tasks

Each task has one owner. IDs in Depends on point to other rows: M is Mihai, T is Maksym, S is Adrian, C is Alexandra.

| ID | Task | Owner | Dates | Depends on | Hands off to | Status |
| --- | --- | --- | --- | --- | --- | --- |
| M1 | Explore the corpus: sizes per source, lengths, duplicates | Mihai | Dec 21 | – | M2 | Not started |
| M2 | Cleaning pipeline: Unicode, length ratio, deduplication | Mihai | Dec 22 | M1 | M3 | Not started |
| M3 | Train, dev and test splits by source (gate) | Mihai | Dec 23 | M2 | Maksym, Adrian | Not started |
| M4 | Evaluation harness: chrF++, BLEU, per-source scores | Mihai | Dec 27–28 | M3 | Everyone | Not started |
| M5 | Re-measure the baseline on the test split | Mihai | Dec 29–30 | M4, C1 | Everyone (the targets) | Not started |
| M6 | Monolingual Romanian and Aromanian text (gate) | Mihai | Dec 29–Jan 4 | – | Maksym | Not started |
| M7 | Significance-test module | Mihai | Jan 5–7 | M4 | M10 | Not started |
| M8 | Second-pass cleaning with teacher scores | Mihai | Jan 7–9 | T2 | Adrian | Not started |
| M11 | Radio Romania International crawl (fallback) | Mihai | Jan 10–17 | M6 | Team, if needed | Not started |
| M9 | Student evaluations and ablation tables | Mihai | Jan 11–18 | S3 | Report | Not started |
| M10 | Final significance tests against the baseline | Mihai | Jan 18–21 | M7, S4, C3 | Report, slides | Not started |
| M12 | Data and evaluation report sections, slides, Jan 22 session | Mihai | Jan 20–24 | M9, M10 | Team | Not started |
| T1 | NLLB fine-tuning script from the course recipe | Maksym | Dec 21–23 | – | T2 | Not started |
| T2 | Fine-tune NLLB-200 1.3B, both directions | Maksym | Dec 27–Jan 5 | M3, T1 | T4, M8 | Not started |
| T3 | Optional: NLLB-200 3.3B or an open model | Maksym | Dec 28–Jan 8 | M3, T1 | T4 | Not started |
| T4 | Forward and back-translation of monolingual text | Maksym | Jan 4–10 | T2, M6 | Adrian (first batch Jan 7) | Not started |
| T5 | Filter synthetic pairs by score and round trip | Maksym | Jan 8–11 | T4 | Adrian | Not started |
| S1 | SentencePiece vocabulary, 16k pieces shared | Adrian | Dec 28–30 | M3 | S2 | Not started |
| S2 | Training pipeline and a real-pairs-only student | Adrian | Dec 28–Jan 6 | S1, M4 | Alexandra (early checkpoint) | Not started |
| S3 | Students S, M and L on real and synthetic pairs | Adrian | Jan 7–16 | T4, T5, M8 | Mihai, Alexandra | Not started |
| S4 | Final fine-tune and checkpoint averaging | Adrian | Jan 14–18 | S3 | Mihai, Alexandra | Not started |
| C1 | Reproduce the baseline and build the timing harness | Alexandra | Dec 21–30 | – | M5 | Not started |
| C2 | CTranslate2 export of an early student | Alexandra | Jan 4–9 | S2 | C4 | Not started |
| C3 | Decoding sweep: greedy, beam 2 and 4, batching | Alexandra | Jan 12–19 | S3 | M10 | Not started |
| C4 | Final Colab notebook that runs end to end | Alexandra | Jan 15–23 | C2, S4 | C5 | Not started |
| C5 | README, pinned requirements, model cards on the Hub | Alexandra | Jan 18–24 | C4 | Team | Not started |
| R1 | Report and slides, each member’s own part | All | Jan 20–24 | – | Code freeze | Not started |

T4 starts on Jan 4 from T2’s best checkpoint so far; T2’s final checkpoint follows on Jan 5.

## Gates and milestones

A late gate pushes every task after it back by the same number of days, so these dates matter most.

- Dec 23, 2026 **Splits ready.** Mihai hands the train, dev and test splits to Maksym and Adrian, before the Christmas break.
- Dec 28, 2026 **Evaluation harness ready.** Everyone scores their models the same way from here on.
- Jan 4, 2027 **Monolingual text ready.** Mihai hands the Romanian and Aromanian text to Maksym for translation.
- Jan 7, 2027 **First synthetic batch.** Maksym hands it to Adrian, so student training can start.
- Jan 11, 2027 **Filtered synthetic data complete.**
- Jan 16, 2027 **Go/no-go.** If no student is on track to beat the baseline on both chrF++ and speed, Mihai's Radio Romania International crawl becomes the fallback deliverable.
- Jan 18, 2027 **Final student.** Adrian hands it to Alexandra for the notebook and to Mihai for the final tests.
- Jan 22, 2027 **Projects session.** The last class; the team shows a working notebook.
- Jan 24, 2027 **Code freeze.**

## After the freeze

Three steps remain after Jan 24, and their dates depend on announcements from the instructor.

| Step | Owner | When |
| --- | --- | --- |
| Run the final student and the baseline on the hidden test set, with significance tests | Mihai, with Alexandra’s notebook | A few days before the presentation, once the test set is released |
| Update the report and slides with the hidden-test results | All | Right after the hidden-test run |
| Present; each member answers individual questions | All | Exam session, date to be announced |
