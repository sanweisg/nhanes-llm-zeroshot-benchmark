# Data dictionary

All files are derived from NHANES 2021–2023 public-use data (de-identified).

| File | Rows | Content |
|---|---|---|
| `nhanes_analytic_2021_v2.csv` | 5,005 | Analytic dataset: 8 predictors, three outcomes, `WTMEC2YR`, design variables |
| `test300_v2_HTN.csv` / `_DIAB.csv` / `_DEPR.csv` | 300 each | Held-out test sets (seed 42) |
| `traditional_baselines_v2.csv` | — | Trained-model metrics on the test sets |
| `traditional_v2_pred.csv` | — | Per-respondent predicted probabilities (with SEQN) |
| `llm_v2_qwen4.csv` | 2,700 | Qwen4 outputs: 3 outcomes × 3 prompts × 300, `p_yes`, `finish_reason` |
| `llm_v2_qwen_cal.csv` | 900 | Qwen4 basic prompt on the calibration sample (300 per outcome) |
| `llm_v2_muse.csv` | 900 | Muse outputs (basic prompt, reasoning low) |
| `llm_v2_qwen3_8b.csv` / `llm_v2_llama31_8b.csv` | 900 each | 8B-model outputs (basic prompt) |
| `llm_v2_fewshot_stability.csv` | 1,800 | Qwen4 few-shot with example sets 101 and 202 |
| `llm_v2_hba1c_qwen.csv` | 292 | Qwen4 with HbA1c added, diabetes test rows with HbA1c measured |
| `traditional_hba1c.csv` / `traditional_hba1c_pred.csv` | — | Trained models refitted with HbA1c |
| `v2_main_summary.csv` | — | All metrics per outcome and model |
| `v2_auc_ci.csv` | — | AUC bootstrap CIs and paired differences |
| `v2_calibration.csv`, `v2_calibration_slope.csv` | — | Platt calibration, calibration intercept/slope |
| `v2_delong.csv` | 9 | DeLong tests |
| `v2_dca.csv` | — | Decision-curve net benefit |
| `v2_bacc_brier_ci.csv` | 9 | Bootstrap CIs for balanced accuracy and Brier |
| `v2_subgroups.csv`, `v2_subgroup_ci.csv`, `v2_fairness.csv` | — | Subgroup performance |
| `v2_youden.csv` | — | Youden thresholds |
| `v2_fewshot_stability_summary.csv`, `v2_fewshot_stability_agg.csv` | — | Few-shot stability |
| `v2_hba1c_sensitivity.csv` | 10 | HbA1c sensitivity |
| `v2_small_models_summary.csv` | 6 | Two 8B models |
| `v2_cost.csv` | 4 | Runtime and GPU memory |
| `tripod_ai_checklist_filled.csv`, `tripod_llm_checklist_filled.csv` | 52 / 49 | Filled checklists |
| `table1_characteristics_v2.csv` | — | Weighted sample characteristics |
| `fig5_calibration_v2.csv` | — | Calibration curve data (quintiles) |

## Added: external validation (NHANES 2017-2018) and Muse HbA1c sensitivity

| File | Content |
|---|---|
| 
hanes_analytic_2017_v2.csv | NHANES 2017-2018 analytic dataset (same 8 features and 3 outcomes; BPX_J auscultatory readings, BPQ050A medication) |
| 	est300_2017_*.csv | External test sets, 300 per outcome (seed 42) |
| external_2017_traditional.csv, external_2017_traditional_pred.csv | Trained models (fit on 2021-2023) applied to the external test sets |
| llm_external_2017_qwen4.csv, external_2017_qwen_summary.csv, external_2017_delong.csv | Qwen4-35B external predictions, summary and DeLong tests |
| llm_v2_hba1c_muse.csv | Muse-30B on the 292 diabetes test respondents with HbA1c added (basic+hba1c prompt) |
