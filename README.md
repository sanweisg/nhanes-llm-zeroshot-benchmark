# Zero-shot LLM prediction of NHANES outcomes: code and derived data

This repository holds the analysis code, derived datasets, tables and figures for a benchmark study that compares open-source large language models (LLMs) with trained machine-learning models for predicting three individual outcomes from short NHANES 2021–2023 profiles: hypertension, diabetes and depression.

The study is a benchmark, not a new predictor. Its main findings are negative: with continuous token-probability scores and no outcome component among the predictors, a 35B LLM was not distinguishable from logistic regression for hypertension and diabetes and had lower discrimination for depression; LLM scores were miscalibrated, and independent Platt scaling fixed the Brier score without changing discrimination.

## Data

NHANES 2021–2023 (cycle L) public-use files from the US National Center for Health Statistics: `DEMO_L`, `BPXO_L`, `BMX_L`, `GHB_L`, `DIQ_L`, `DPQ_L`, `BPQ_L`, `SMQ_L` (https://wwwn.cdc.gov/nchs/nhanes/). Download them into `rep2021/` before rerunning `Scripts/build_v2.py`.

`Data/nhanes_analytic_2021_v2.csv` is the derived analytic dataset (de-identified, SEQN is the public NHANES respondent code). Outcomes:

- Hypertension: mean SBP ≥ 130 mmHg or mean DBP ≥ 80 mmHg (oscillometric readings) or current antihypertensive use (BPQ150 = 1).
- Diabetes: HbA1c ≥ 6.5% or self-reported diagnosis (DIQ010 = 1).
- Depression: PHQ-9 ≥ 10, scored only when all nine items were answered.

Eight predictors: age, sex, race/ethnicity, education, income-to-poverty ratio, BMI, waist circumference, current smoking (SMQ020 = 1 and SMQ040 in {1, 2}). HbA1c, blood pressure, antihypertensive use and PHQ-9 items are excluded because each is part of an outcome definition.

For each outcome, 300 respondents form a stratified test set (random seed 42); the rest is the training set.

## Models

- Trained models: logistic regression, random forest, XGBoost, LightGBM.
- LLMs run locally with llama.cpp b13435 on one RTX 4080 Laptop (12 GB), temperature 0, top-10 log-probabilities, no speculative decoding, no flash-attention flag:
  - Qwen4-35B-A3B (UD-IQ4_XS), thinking disabled, max 4 tokens, three prompts (basic, with definition, few-shot);
  - Muse-Glimmer-1.5-30B (UD-Q3_K_XL), reasoning effort low, max 600 tokens (one retry at 900), basic prompt;
  - Qwen3-8B (Q4_K_M), thinking disabled, basic prompt;
  - Llama-3.1-8B-Instruct (Q4_K_M), basic prompt.
- Continuous score: `p_yes = exp(log p_Yes) / (exp(log p_Yes) + exp(log p_No))` at the first answer position; binary answer: first word Yes/No.

## Main results (300-person test sets)

| Outcome | Logistic AUC | Qwen4 AUC | Muse AUC | Qwen3-8B AUC | Llama-3.1-8B AUC |
|---|---|---|---|---|---|
| Hypertension | 0.772 | 0.752 | 0.668 | 0.618 | 0.654 |
| Diabetes | 0.799 | 0.760 | 0.747 | 0.704 | 0.723 |
| Depression | 0.749 | 0.664 | 0.676 | 0.616 | 0.622 |

External validation (NHANES 2017–2018, 300 per outcome): logistic regression AUC 0.801, 0.740 and 0.712; Qwen4-35B 0.756, 0.651 and 0.646 (DeLong p versus logistic regression 0.006, <0.001 and 0.159).

Qwen4 vs logistic regression DeLong p = 0.218, 0.147 and 0.006. Qwen4 positive rates: 64.0%, 25.0% and 20.3% against observed 55.0%, 16.3% and 12.7%. Independent Platt scaling reduced Qwen4 Brier scores from 0.254/0.176/0.198 to 0.207/0.120/0.107 with AUC unchanged.

Full-sample evaluation (Qwen4 zero-shot vs five-fold out-of-fold trained models): AUC 0.739, 0.735 and 0.657 for Qwen4 against 0.767, 0.792 and 0.701 for logistic regression (DeLong p < 0.001 for all three); survey-weighted AUC 0.749, 0.764 and 0.639 against 0.780, 0.812 and 0.681 with non-overlapping balanced-repeated-replication intervals.

## Layout

- `Scripts/` — analysis code; `README.txt` gives the run order (1–26).
- `Data/` — derived analytic dataset, test sets, per-respondent LLM outputs, summary tables, filled TRIPOD+AI and TRIPOD-LLM checklists.
- `Tables/` — main manuscript tables (CSV).
- `Figures/` — seven figures as PDF and 300 dpi TIFF, rendered with R 4.6.1 and ggplot2 4.0.3 (`Scripts/make_figures_v3.R`).

## Reproduce

Python 3.12 with pandas 2.3, numpy, scikit-learn 1.9, xgboost 3.4, lightgbm 4.7, scipy, python-docx; R 4.6.1 with ggplot2 4.0.3 and patchwork. Start the model servers on port 8080/8081 as described in `Scripts/README.txt`, then run the scripts in order. Raw LLM outputs in `Data/` allow the summaries, tables and figures to be rebuilt without rerunning the models.

## Notes

- External validation used NHANES 2017–2018 (cycle J) with 300 respondents per outcome; trained models were applied unchanged and Qwen4-35B answered the basic prompt zero-shot. Muse-30B was also run on the external sample with the basic prompt and low reasoning effort (AUC 0.656, 0.660 and 0.525).
- The HbA1c sensitivity analysis was run for Qwen4-35B, Muse-30B and the four trained models on the 292 test respondents with HbA1c measured.
- Subgroup estimates are descriptive; no design-based variance estimation was performed.

## License

Code: MIT (`LICENSE`). Derived data, tables and figures: CC BY 4.0.


