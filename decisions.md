# Decisions

Every decision in this project, with its reason, oldest first. "Decided by" separates the choices a person made from the defaults set while implementing; anyone on the team can challenge either kind. A changed decision gets a new entry that points to the old one.

The model approach (a large teacher, a small distilled student, CTranslate2 int8) and its reasons are in the [project plan](overleaf-plan/acl_latex.tex).

## Project

### D1. The code freezes on Jan 24, 2027
- **Date, decided by:** Dec 21, 2026, Mihai
- **Why:** it is the last day of the semester.
- **Passed over:** freezing for the Projects session on Jan 22. The team shows a working notebook there and still has two days to finish.

### D2. Mihai owns the monolingual text and the Radio Romania International crawl
- **Date, decided by:** Dec 21, 2026, Mihai
- **Why:** the plan needs both but gave them no owner, and they belong with the other data work.

### D3. No tasks on Dec 24–26 or Dec 31–Jan 2
- **Date, decided by:** Dec 21, 2026, Mihai
- **Why:** holidays. The splits are therefore due on Dec 23, because teacher training starts on Dec 27. GPU jobs may run unattended.

## Data

### D4. The repo holds no corpus text, only scripts, row IDs and counts
- **Date, decided by:** Dec 21, 2026, project plan
- **Why:** the corpus is gated and licensed CC BY-NC 4.0, and this repo is public. `data/raw/` is in `.gitignore`, and each teammate downloads the CSV with their own account.

### D5. A pair is identified by the CSV's first column, not its line number
- **Date, decided by:** Dec 22, 2026, set while implementing
- **Why:** the ID is unique and survives filtering and sorting. Line numbers would shift with every change.

### D6. We clean and train on the Cunia spelling
- **Date, decided by:** Dec 22, 2026, set while implementing
- **Why:** the baseline notebook scores against `rup_cunia`. The DIARO text stays reachable through the row ID for the spelling ablation.

### D7. `micul_print` is left out
- **Date, decided by:** Dec 22, 2026, Mihai
- **Why:** its Aromanian side has no `ã` at all, so all 623 pairs break the Cunia spelling. They would teach the student wrong spelling and penalize correct output in dev and test. They are 0.8% of the pairs.
- **Passed over:** training on it but keeping it out of dev and test; keeping it everywhere.

### D8. Pairs with a length ratio outside 0.5 to 2.0 are dropped
- **Date, decided by:** Dec 22, 2026, Mihai
- **Why:** such pairs are usually misaligned; the ones we read were. The filter removes 334 pairs, 296 of them from the Bible. The teacher-score pass in January can catch subtler errors.
- **Exempt:** both dictionaries, where one word often matches a longer phrase and the filter would remove 3,109 entries, and pairs whose longer side is under 20 characters.
- **Passed over:** 0.6 to 1.67, which already cuts into free translations in `divina_comedie`; 0.67 to 1.5, which drops 1,267 pairs.

### D9. The `dictionar_cuvinte` word pairs stay in the training data
- **Date, decided by:** Dec 22, 2026, Mihai
- **Why:** they carry vocabulary the sentences lack. The `source` column lets Maksym and Adrian filter or down-weight them. After cleaning they are 26,503 of 74,659 pairs.
- **Limits:** they never enter dev or test, because the baseline notebook leaves them out of its benchmark too.

### D10. Page headers and page numbers are stripped, and 169 pairs are dropped
- **Date, decided by:** Dec 22, 2026, set while implementing
- **Why:** `eroi_patati` and `un_veac_de_poezie_aromana` carry running headers, page and chapter numbers and scanner notes inside sentences. They are removed where the pattern is certain. In 169 `eroi_patati` pairs the Aromanian sentence contains a number that the Romanian side lacks. Most are page numbers but some are real ("100"), so the pair is dropped instead of guessing.

### D11. Duplicates ignore case and punctuation, and the authors' `train` copy is kept
- **Date, decided by:** Dec 22, 2026, set while implementing
- **Why:** copies that differ only in case or punctuation add nothing and could leak between splits. Keeping the `train` copy means a `val` pair left in the corpus does not also occur in `train`. This removes 1,364 pairs.

### D12. Missing diacritics, quotes and dashes are left as they are
- **Date, decided by:** Dec 22, 2026, set while implementing
- **Why:** the Bible, 40% of the clean pairs, lost part of its `ã` in OCR, and restoring them would mean guessing. Scores on Bible sentences are therefore noisier, which is one more reason to report scores per source.

### D13. Dev and test combine the authors' `val` rows with whole chapters of `eroi_patati`
- **Date, decided by:** Dec 22, 2026, Mihai
- **Why:** the baseline may never have seen the `val` rows, which makes them the fairest test available. But 74% of the usable ones are Bible verses, so the Bible is capped at 440 pairs per set and chapters of the only modern novel are added. Dev has 992 pairs, 44% Bible; test has 1,015, 43% Bible.
- **Limits:** the baseline may have trained on `eroi_patati`, so results are reported per source and also for the `val` rows alone.
- **Passed over:** `val` rows only, where a win would mostly mean a win on the Bible; a fresh random sample from all sources, which is mostly text the baseline probably trained on.

### D14. The novel is held out by whole chapters, not by random sentences
- **Date, decided by:** Dec 22, 2026, Mihai, as part of D13; the chapters were drawn at random
- **Why:** random sentences would leave their neighbours from the same scene in train. Whole chapters are closer to an unseen document. Dev has chapters 20 and 32, test has 10 and 27.

### D15. A train pair that shares either side with dev or test is dropped
- **Date, decided by:** Dec 22, 2026, set while implementing
- **Why:** a matching sentence in one language is enough to leak. The comparison ignores case and punctuation. The `val` rows had to share no side with the authors' `train` rows to be chosen, so this costs only 8 train pairs. Two more pairs were left out because they repeat within the held-out chapters.

### D16. `val` rows that dev and test do not use go into train
- **Date, decided by:** Dec 22, 2026, set while implementing
- **Why:** they are good training data, and once dev and test are fixed there is no reason to hold them back. That adds 2,013 pairs, mostly dictionary entries and Bible verses.

### D17. Dev and test stay fixed from here on
- **Date, decided by:** Dec 22, 2026, set while implementing
- **Why:** scores can only be compared on the same sentences. Later cleaning, such as the teacher-score pass in January, changes train only. Models are chosen on dev; test is kept for the final numbers.

## Open

- **What the baseline was trained on.** Its notebook says the corpus "has been used to train" it, but not whether the `val` rows or `eroi_patati` were included. Our plan states that the baseline has seen every sentence we can hold out, which goes further than that. To ask the instructor.
