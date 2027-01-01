# JMS submission package (Journal of Medical Systems)

Snapshot copied from the author's working folder `JMS_投稿包` on 2027-01-01 00:30 (Beijing time).
Everything a reviewer or another AI needs to check the manuscript is here: the Word files, the 600 dpi figures, the table CSVs, and the source data/scripts elsewhere in this repository.

## Files

| File | What it is |
|---|---|
| `Manuscript_JMS.docx` | Main manuscript. Structured abstract 246 words; main text 3,656 words (Introduction to Conclusions, headings included; abstract, references, tables and figure legends excluded); declarations 336 words, so main text plus declarations is 3,994; 3 tables; 4 figure legends; 18 references; continuous line numbers |
| `Supplementary_Materials.docx` | Tables S1–S30, Figures S1–S4 (embedded at 600 dpi), prompt texts, TRIPOD+AI (S6) and TRIPOD-LLM (S7) checklists |
| `Cover_Letter_JMS.docx` | Cover letter |
| `Title_page_JMS.docx` | Title page (same sentence-case title as the manuscript) |
| `Suggested_reviewers_JMS.docx` | Blank template; the author fills in 3 + 2 names before submitting (optional field in Editorial Manager) |
| `Model_card_and_Datasheet.docx` | Model card (Part A) and dataset datasheet (Part B), encouraged by the journal |
| `Figures/` | 4 main figures and 4 supplementary figures, 600 dpi TIFF + vector PDF |
| `Tables/` | `table1_characteristics.csv`, `table2_test_set.csv`, `table3_full_external.csv` — identical to the tables in the manuscript |
| `JMS_投稿清单.docx`, `投稿上传清单_JMS.docx` | Internal checklists (Chinese); not for upload |
| `ethics_survey_60_NHANES_papers.csv` + `.md` | Survey of how 60 recent NHANES papers word their ethics statement (PubMed Central, 2024-2026): 24 name only the NCHS board plus an exempt/no-additional-approval sentence, 14 name only the NCHS board, 10 say exempt/not applicable without naming a committee, 9 have their own institutional approval number (mostly studies that also used a local cohort) |

## Numbers a checker should confirm against the manuscript

- Test sets (n = 300 per outcome), AUC: logistic regression 0.772 / 0.799 / 0.749; Qwen4-35B 0.748 / 0.771 / 0.664; Muse-30B 0.668 / 0.747 / 0.676 (hypertension, diabetes, depression).
- Test-set DeLong p vs logistic regression: Qwen4 0.160 / 0.299 / 0.006 (significant only for depression); Muse <0.001 / 0.130 / 0.123 (significant only for hypertension).
- Full analytic samples (4,963 / 5,005 / 4,440), AUC: Qwen4 0.737 / 0.737 / 0.657; Muse 0.699 / 0.690 / 0.637; logistic 0.767 / 0.792 / 0.701 (p < 0.001 each). Survey-weighted AUC: Qwen4 0.747 / 0.764 / 0.639; Muse 0.715 / 0.699 / 0.631; logistic 0.780 / 0.812 / 0.681. Weighted difference vs logistic: Qwen4 −0.034 / −0.048 / −0.042; Muse −0.065 / −0.113 / −0.051 (depression CI −0.103 to 0.001, includes zero).
- External NHANES 2017–2018: logistic 0.801 / 0.740 / 0.712; Qwen4 0.750 / 0.653 / 0.646 (p vs logistic 0.004 / <0.001 / 0.159); Muse 0.656 / 0.660 / 0.525 (p < 0.001 / 0.017 / 0.004, all three significant).
- Few-shot stability: identical answer under all three example sets in 77.7% / 78.3% / 58.0% of respondents; pairwise agreement between seeds 101 and 202 was 87.3% / 88.3% / 75.3% (Table S9).
- Muse-30B full-sample answers came from a separate run on a rented RTX 5090; on the 300 overlapping test respondents they agreed with the laptop test-set answers in 844 of 900 cases, and the repeat of the 900 test calls agreed in 93.7% (Table S29, Table S30).

## Raw data behind these numbers

- `Data/llm_fullsample_qwen4.csv`, `Data/llm_fullsample_muse.csv` (14,408 rows each)
- `Data/llm_v2_qwen4.csv`, `Data/llm_v2_muse.csv` (test sets, 900 rows each)
- `Data/v2_fullsample_summary.csv`, `Data/v3_fullsample_muse_summary.csv`, `Data/v2_fullsample_delong.csv`, `Data/v3_fullsample_muse_delong.csv`, `Data/v2_fullsample_brr_diff.csv`, `Data/v3_fullsample_muse_brr_diff.csv`
- `Data/v2_auc_ci.csv`, `Data/v2_delong.csv`, `Data/v2_main_summary.csv`, `Data/external_2017_*.csv`
- `Data/rental_muse_test900.csv`, `Data/rental_muse_agreement.csv`, `Data/rental_muse_determinism20.csv`
- `Data/llm_v2_fewshot_stability.csv` (seeds 101 and 202) and `Data/llm_v2_qwen4.csv` (seed 42 few-shot rows)
- `Scripts/make_manuscript_v4.py`, `Scripts/make_manuscript_jms.py`, `Scripts/make_supp_v2.py`, `Scripts/add_supp_v3.py`, `Scripts/add_supp_v5.py`, `Scripts/add_supp_v6.py`, `Scripts/make_figures_v5.R`, `Scripts/make_figures_v4.R`, `Scripts/make_model_card.py`

## Known open items before submission

- `Suggested_reviewers_JMS.docx` is a blank template (Editorial Manager field, usually optional).
- Reference style is numbered Springer-like, not fully re-typeset to Springer Basic.
- Reference [1] is an arXiv preprint (the only source for that claim).
- The ethics statement relies on Article 32 of the Measures for Ethical Review of Life Science and Medical Research Involving Human Subjects (2023) (public or anonymised data, no harm, no sensitive personal information: may be exempt) and states that the study met these conditions and was therefore exempt, so no approval from the Medical Ethics Review Committee of North China University of Science and Technology was required. The committee has not been contacted; if the editor asks for a committee confirmation, call the committee (only a telephone number was available) and replace the sentence with its wording. The cover letter carries the same statement.
