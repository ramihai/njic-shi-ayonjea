# Baseline results

The scores to beat: [aronlp/NLLB-rup-ron-eng](https://huggingface.co/aronlp/NLLB-rup-ron-eng), converted to int8 and run with its notebook's settings (beam 4, batches of 16). Each cell is chrF++ / BLEU.

| | dev ron→rup | dev rup→ron | test ron→rup | test rup→ron |
|---|--:|--:|--:|--:|
| **All** | **52.51 / 26.67** | **55.42 / 39.68** | **52.05 / 26.62** | **54.22 / 38.22** |
| Authors' `val` rows | 60.40 / 34.45 | 64.95 / 49.88 | 60.47 / 35.09 | 63.21 / 48.25 |
| `bible` | 66.80 / 40.12 | 72.72 / 57.91 | 67.28 / 41.05 | 70.69 / 55.89 |
| `dictionar_expresii` | 21.56 / 11.13 | 19.81 / 16.84 | 19.15 / 4.15 | 23.08 / 8.24 |
| `divina_comedie` | 31.02 / 9.06 | 29.22 / 6.81 | 36.10 / 8.22 | 30.04 / 7.60 |
| `eroi_patati` | 30.59 / 5.85 | 30.12 / 9.55 | 30.38 / 5.15 | 31.65 / 10.50 |
| `george_vranea` | 62.84 / 35.96 | 69.39 / 55.97 | 50.48 / 26.84 | 61.19 / 48.32 |
| `tao_tza` | 42.45 / 14.39 | 39.62 / 10.04 | 27.20 / 4.46 | 37.39 / 19.50 |
| `tom_sawyer` | 40.28 / 12.79 | 40.24 / 20.15 | 42.39 / 17.51 | 43.05 / 25.06 |
| `un_veac_de_poezie_aromana` | 24.74 / 3.85 | 26.30 / 6.15 | 25.27 / 4.16 | 26.16 / 7.72 |

- `eroi_patati` scores low partly because its two sides translate each other loosely, so even a good translation differs from the reference.
- Encoding repair changes nothing here: the baseline already writes `ș` and `ț`.

**Speed is not measured yet.** It needs the shared timing harness.

## Has the baseline seen our test sentences?

Probably not the authors' `val` rows, which are 701 of the 992 dev pairs and 705 of the 1,015 test pairs. `eval/seen_data_test.py` compares the baseline on the 701 `val` rows of dev with 701 rows that the authors marked `train`, from the same sources and of similar length:

| Direction | chrF++ on train | chrF++ on val | Sentence chrF++ gap (95% interval) | Log-probability gap per token (95% interval) |
|---|--:|--:|--:|--:|
| ron-rup | 65.49 | 60.40 | +4.8 (2.3 to 7.2) | +0.34 (0.24 to 0.44) |
| rup-ron | 70.65 | 64.95 | +6.5 (3.7 to 9.3) | +0.41 (0.29 to 0.52) |

It does clearly better on the train rows in both directions, and gives their references a higher probability in every one of the seven sources. Two other random train samples gave the same log-probability gap, and compared with each other they showed none.

This is evidence, not proof. The test also cannot say anything about `eroi_patati`, because the authors did not mark any of its rows as held out.

## How it was run

- Model revision `e395a195709952ff504f87ec0bf0a6fd251563ff`, CTranslate2 4.9.4, transformers 4.57.6, sacreBLEU 2.6.0
- Apple M4 Pro (8 performance and 4 efficiency cores), macOS 27.3.1, 2 workers with 4 threads each. The number of workers does not change the translations.
- On 48 trial translations the script's output was identical to that of the notebook's code on the same machine.
- On the notebook's own 10 sentences we get 60.35 and 65.12 chrF++, and the notebook reports 61.65 and 65.42. The likely reason is that int8 math rounds differently on this processor than on Colab's. **For the final comparison, run the baseline and the student on the same machine.**
