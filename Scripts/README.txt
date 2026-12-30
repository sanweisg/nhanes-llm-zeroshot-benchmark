Scripts run order (working directory: nhanes_fairness; NHANES .xpt files in rep2021/)
1. build_v2.py              -> rep2021/nhanes_analytic_2021_v2.csv, test300_v2_*.csv
2. traditional_v2.py        -> traditional_baselines_v2.csv, traditional_v2_pred.csv
3. llm_v2_qwen.py           -> llm_v2_qwen4.csv (Qwen4, 3 prompts x 3 outcomes x 300, logprobs; server port 8080)
4. llm_v2_qwen_cal.py       -> llm_v2_qwen_cal.csv (calibration sample, 300 per outcome, training set)
5. muse_v2.py               -> llm_v2_muse.csv (Muse, reasoning low, 3 x 300, logprobs; server port 8081)
6. analyze_v2_full.py       -> v2_main_summary.csv, v2_auc_ci.csv, v2_calibration.csv, v2_subgroups.csv
7. v2_youden.py             -> v2_youden.csv
8. table1_v2.py             -> table1_characteristics_v2.csv
9. make_figdata_v2.py       -> fig1_auc_v2.csv ... fig4_age_v2.csv

Added analyses (v3):
10. v2_stats_additions.py    -> v2_delong.csv, v2_calibration_slope.csv, v2_bacc_brier_ci.csv
11. v2_dca_subgroup.py       -> v2_dca.csv, v2_subgroup_ci.csv
12. v2_fairness.py           -> v2_fairness.csv, v2_cost.csv
13. llm_v2_fewshot_stability.py -> llm_v2_fewshot_stability.csv (2 extra example sets, seeds 101/202, 1800 calls)
14. v2_fewshot_summary.py    -> v2_fewshot_stability_summary.csv, v2_fewshot_stability_agg.csv
15. llm_v2_hba1c.py qwen 8080 -> llm_v2_hba1c_qwen.csv (HbA1c added, 292 DIAB test rows)
16. traditional_v2_hba1c.py  -> traditional_hba1c.csv, traditional_hba1c_pred.csv
17. v2_hba1c_summary.py      -> v2_hba1c_sensitivity.csv
18. llm_v2_small.py qwen3_8b 8080 think -> llm_v2_qwen3_8b.csv
19. llm_v2_small.py llama31_8b 8080     -> llm_v2_llama31_8b.csv
20. v2_small_summary.py      -> v2_small_models_summary.csv
21. make_fig5_data.py        -> fig5_calibration_v2.csv
22. make_figures_v3.R        -> figures_v3/*.pdf, *.tiff (7 figures; R 4.6.1, ggplot2 4.0.3)
23. make_checklists.py       -> tripod_ai_checklist_filled.csv, tripod_llm_checklist_filled.csv
24. make_manuscript_v4.py    -> English manuscript + Tables/*.csv (current builder; 3 tables, 4 figures)
25. make_manuscript_v5_zh.py -> Chinese manuscript
26. make_supp_v2.py          -> Supplementary_Materials.docx (S1-S21), Cover_Letter.docx
27. add_supp_v3.py           -> appends Tables S22-S24 and Figures S1-S4
28. add_supp_v5.py           -> appends Tables S25-S28 (full-sample calibration, calibration transfer, diabetes sensitivity with refitted models). Run 26 -> 27 -> 28 in this order. add_supp_v4.py is superseded (S25-S27 only) and must not be run after add_supp_v5.py.
29. make_manuscript_bmc.py / make_manuscript_jms.py -> journal-specific versions from the English manuscript

Model servers:
llama-server.exe -m Qwen4-35B-A3B-UD-IQ4_XS-00001-of-00002.gguf -c 4096 -t 8 --port 8080 --host 127.0.0.1
llama-server.exe -m Muse-Glimmer-1.5-30B-UD-Q3_K_XL.gguf -c 4096 -t 8 --port 8081 --host 127.0.0.1
llama-server.exe -m Qwen3-8B-Q4_K_M.gguf -c 4096 -t 8 --port 8080 --host 127.0.0.1
llama-server.exe -m Meta-Llama-3.1-8B-Instruct-Q4_K_M.gguf -c 4096 -t 8 --port 8080 --host 127.0.0.1
All runs: temperature 0, no speculative decoding, no flash-attention flag, top-10 log-probabilities.
