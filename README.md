# Zero-shot LLM prediction of NHANES outcomes: code and derived data

This repository holds the analysis code, derived datasets, tables and figures for a benchmark study that compares open-weight large language models (LLMs) with trained machine-learning models for predicting three individual outcomes from short NHANES 2021–2023 profiles: hypertension, diabetes and depression.

The study is a benchmark, not a new predictor. Its main findings are negative: on the full analytic samples, a 35B LLM answering zero-shot reached lower AUC than logistic regression trained on the same eight features for all three outcomes (DeLong p < 0.001), with the same ordering under survey weights; on 300-person test sets Qwen4 differed from logistic regression only for depression (p = 0.160, 0.299 and 0.006) and Muse-30B only for hypertension (p < 0.001, 0.130 and 0.123); LLM scores were miscalibrated, and Platt scaling fixed the Brier score without changing discrimination. A logistic model trained on about 300 labelled respondents matched the zero-shot LLM.

## Data

NHANES 2021–2023 (cycle L) public-use files from the US National Center for Health Statistics: `DEMO_L`, `BPXO_L`, `BMX_L`, `GHB_L`, `DIQ_L`, `DPQ_L`, `BPQ_L`, `SMQ_L` (https://wwwn.cdc.gov/nchs/nhanes/). Download them into `rep2021/` before rerunning `Scripts/build_v2.py`.

`Data/nhanes_analytic_2021_v2.csv` is the derived analytic dataset (de-identified, SEQN is the public NHANES respondent code). Outcomes:

- Hypertension: mean SBP ≥ 130 mmHg or mean DBP ≥ 80 mmHg (oscillometric readings) or current antihypertensive use (BPQ150 = 1).
- Diabetes: HbA1c ≥ 6.5% or self-reported diagnosis (DIQ010 = 1). Missing HbA1c without a self-reported diagnosis was coded as no diabetes; 181 of the 5,005 respondents in the diabetes analytic sample fall in this group, and a sensitivity analysis excluding them is reported (Table S27).
- Depression: PHQ-9 ≥ 10, scored only when all nine items were answered.

Eight predictors: age, sex, race/ethnicity, education, income-to-poverty ratio, BMI, waist circumference, current smoking (SMQ020 = 1 and SMQ040 in {1, 2}). HbA1c, blood pressure, antihypertensive use and PHQ-9 items are excluded because each is part of an outcome definition.

For each outcome, 300 respondents form a stratified test set (random seed 42); the rest is the training set.

## Models

- Trained models: logistic regression, random forest, XGBoost, LightGBM.
- LLMs run with llama.cpp b13435 (temperature 0, no speculative decoding, no flash-attention flag). Qwen4-35B-A3B, the two 8B models and the test-set and external Muse-30B answers were produced on one RTX 4080 Laptop (12 GB) with top-10 log-probabilities. The Muse-30B full-sample answers (14,408 calls) and one repeat of the 900 Muse test calls were produced on a rented RTX 5090 (32 GB) with the same build and sampling settings (about 1.7 s per call); the two GPU runs agreed on 93.7% of the 900 test answers and on 844 of the 900 respondents that overlap with the full-sample run:
  - Qwen4-35B-A3B (UD-IQ4_XS), thinking disabled, max 4 tokens, three prompts (basic, with definition, few-shot);
  - Muse-Glimmer-1.5-30B (UD-Q3_K_XL), reasoning effort low, max 600 tokens (one retry at 900), basic prompt;
  - Qwen3-8B (Q4_K_M), thinking disabled, basic prompt;
  - Llama-3.1-8B-Instruct (Q4_K_M), basic prompt.
- Continuous score: `p_yes = exp(log p_Yes) / (exp(log p_Yes) + exp(log p_No))` at the token that carries the answer; binary answer: first word Yes/No.

### Answer scoring and the 68 few-shot reruns

Many Qwen4 answers are wrapped in Markdown (`**Yes**`), so the first-token log-probability is the probability of `*`, not of Yes. Answers were therefore rescored at the token that carries Yes or No (column `p_yes_source`: `first_token` or `answer_token`).

Because the server returns log-probabilities only for the generated token, the Yes/No probability for the 1,100 wrapped test answers was read in a repeat call with the identical prompt. For 520 few-shot test answers the repeat call returned the opposite answer in 68 cases; each of the 68 was then re-queried up to 16 times with the identical prompt, none reproduced the first-run answer, and the first repeat answer was used. In `Data/llm_v2_qwen4.csv` the `raw` column holds the answer actually used, `raw_original` holds the first-run answer for those 68 rows, and `answer_used_from` is `rerun` or `first_run`. The per-row rerun records are in `Data/llm_v2_qwen4_rescore.csv`, `Data/llm_v2_qwen4_pending_fix.csv` (68 rows, `attempts` = 16, `match` = False) and `Data/llm_v2_fewshot_stability_rescore.csv`; recomputing the few-shot positive rate from `raw_original` instead of `raw` gives 67.3% instead of 61.7% for hypertension, because it ignores the 68 rerun answers described in the Methods.

## Main results

300-person test sets:

| Outcome | Logistic AUC | Qwen4 AUC | Muse AUC | Qwen3-8B AUC | Llama-3.1-8B AUC |
|---|---|---|---|---|---|
| Hypertension | 0.772 | 0.748 | 0.668 | 0.618 | 0.654 |
| Diabetes | 0.799 | 0.771 | 0.747 | 0.704 | 0.723 |
| Depression | 0.749 | 0.664 | 0.676 | 0.616 | 0.622 |

Qwen4 versus logistic regression DeLong p = 0.160, 0.299 and 0.006. Qwen4 positive rates: 64.0%, 25.0% and 20.3% against observed 55.0%, 16.3% and 12.7%. Independent Platt scaling reduced Qwen4 Brier scores from 0.261/0.175/0.198 to 0.207/0.118/0.107 with AUC unchanged.

Full-sample evaluation (zero-shot LLMs vs five-fold out-of-fold trained models, n = 4,963 / 5,005 / 4,440): AUC 0.737, 0.737 and 0.657 for Qwen4 and 0.699, 0.690 and 0.637 for Muse against 0.767, 0.792 and 0.701 for logistic regression (DeLong p < 0.001 for all); survey-weighted AUC 0.747, 0.764 and 0.639 for Qwen4 and 0.715, 0.699 and 0.631 for Muse against 0.780, 0.812 and 0.681, with paired weighted differences of −0.034, −0.048 and −0.042 for Qwen4 and −0.065, −0.113 and −0.051 for Muse (balanced repeated replication, 64 replicates, Fay 0.5). The Muse depression weighted difference includes zero (−0.103 to 0.001).

External validation (NHANES 2017–2018, 300 per outcome): logistic regression AUC 0.801, 0.740 and 0.712; Qwen4-35B 0.750, 0.653 and 0.646 (DeLong p versus logistic regression 0.004, <0.001 and 0.159); Muse-30B 0.656, 0.660 and 0.525 (p < 0.001, 0.017 and 0.004; all three significant).

Learning curve (logistic regression on n labelled respondents, 300-person test sets, mean of 20 draws): hypertension 0.758 at n = 300 and 0.772 at the full training set; diabetes 0.772 and 0.799; depression 0.693 and 0.749. Zero-shot Qwen4 reached 0.748, 0.771 and 0.664.


## Submission package (Journal of Medical Systems)

The folder submission_JMS/ holds the Word files, 600 dpi figures and table CSVs of the current submission package, with an index in submission_JMS/README.md.

## Layout

- `Scripts/` — analysis code; `README.txt` gives the run order.
- `Data/` — derived analytic dataset, test sets, per-respondent LLM outputs (including rescore records), summary tables, filled TRIPOD+AI and TRIPOD-LLM checklists.
- `Tables/` — main manuscript tables (CSV): `table1_characteristics.csv`, `table2_test_set.csv`, `table3_full_external.csv`.
- `Figures/` — main figures 1–4 as PDF and 600 dpi TIFF; `Figures/Supplementary_Figures/` — Figures S1–S4 at 600 dpi. Rendered with R 4.6.1 and ggplot2 4.0.3 (`Scripts/make_figures_v5.R`).

## Reproduce

Python 3.12 with pandas 2.3, numpy, scikit-learn 1.9, xgboost 3.4, lightgbm 4.7, scipy, python-docx; R 4.6.1 with ggplot2 4.0.3 and patchwork. Start the model servers on port 8080/8081 as described in `Scripts/README.txt`, then run the scripts in order. Raw LLM outputs in `Data/` allow the summaries, tables and figures to be rebuilt without rerunning the models.

## Notes

- External validation used NHANES 2017–2018 (cycle J) with 300 respondents per outcome; trained models were applied unchanged and Qwen4-35B answered the basic prompt zero-shot. Muse-30B was also run on the external sample with the basic prompt and low reasoning effort (AUC 0.656, 0.660 and 0.525) and on the full samples on a rented RTX 5090 (AUC 0.699, 0.690 and 0.637). Because Muse answers are not reproducible across runs, the full-sample and test-set Muse results come from different runs and GPUs: the 300 test respondents that appear in both runs agree on 844 of 900 answers, and the repeat of the 900 test calls agrees on 93.7%. Table S29 of the manuscript reports both comparisons; Data/rental_muse_test900.csv, Data/rental_muse_agreement.csv and Data/rental_muse_determinism20.csv hold the raw records.
- The HbA1c sensitivity analysis was run for Qwen4-35B, Muse-30B and the four trained models on the 292 test respondents with HbA1c measured. A further analysis excluded the 181 respondents with missing HbA1c and no self-reported diagnosis and refitted the four trained models on the remaining training set (4,532 respondents): full sample n = 4,824, Qwen4 AUC 0.738, logistic 0.793 (weighted 0.766 and 0.812; paired weighted difference −0.046, 95% CI −0.062 to −0.031); test set n = 292, logistic 0.800, Qwen4 0.772 (DeLong p = 0.285). Tables S27 and S28.
- Calibration was also checked in the full samples (five-fold cross-fitted Platt scaling) and by transferring the 2021–2023 calibration parameters to the 2017–2018 sample (Tables S25 and S26).
- Subgroup estimates are descriptive; no design-based variance estimation was performed.

## License

Code: MIT (`LICENSE`). Derived data, tables and figures: CC BY 4.0.
