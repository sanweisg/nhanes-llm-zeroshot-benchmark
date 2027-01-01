# JMS submission package (Journal of Medical Systems)

Snapshot copied from the author's working folder `JMS_投稿包` on 2027-01-02 02:00 (Beijing time).
Everything a reviewer or another AI needs to check the manuscript is here: the Word files, the 600 dpi figures, the table CSVs, and the source data/scripts elsewhere in this repository.

## Files

| File | What it is |
|---|---|
| `Manuscript_JMS.docx` | Main manuscript. Structured abstract 248 words; main text 3,691 words (Introduction to Conclusions, headings included; abstract, references, tables and figure legends excluded); statements 309 words; 3 tables; 4 figures embedded in the body with captions (600 dpi TIFF + PDF uploaded separately); 18 references in Springer numbered style with DOI links; page numbers; continuous line numbers |
| `Supplementary_Materials.docx` / `ESM_1.pdf` | Online Resource 1: Tables S1–S30, Figures S1–S4 (embedded at 600 dpi), prompt texts, TRIPOD+AI (S6) and TRIPOD-LLM (S7) checklists |
| `Model_card_and_Datasheet.docx` / `ESM_2.pdf` | Online Resource 2: model card (Part A) and dataset datasheet (Part B) |
| `Cover_Letter_JMS.docx` | Cover letter (dated 1 January 2027, first person singular) |
| `Title_page_JMS.docx` | Title page with author contributions and AI disclosure |
| `Suggested_reviewers_JMS.docx` | Blank template (optional field); the author fills 3 + 2 names before submitting |
| `Figures/Fig1–Fig4.tiff` + `.pdf`, `Figures/FigS1–FigS4.tiff` + `.pdf` | 600 dpi TIFF and vector PDF, all in one folder |
| `Tables/table1_characteristics.csv`, `table2_full_external.csv`, `table3_test_set.csv` | Identical to the tables in the manuscript |
| `ethics_survey_60_NHANES_papers.csv` + `.md` | Survey of how 60 recent NHANES papers word their ethics statement |
| `JMS_投稿清单.docx`, `投稿上传清单_JMS.docx` | Internal checklists (Chinese); not for upload |

## What changed on 2027-01-02 (format pass against the JMS guidelines page)

- Body font 10 pt Times New Roman; automatic page number in the footer.
- Heading "Statements and Declarations"; "Competing interests" and "Consent to publish".
- Figure captions start with bold "Fig. N" (no punctuation after the number, no final period); panel letters (a)(b)(c).
- Tables and figures numbered by first citation: Table 1 baseline, Table 2 full sample and external, Table 3 test sets; Fig. 1 AUC in three settings, Fig. 2 prompt sensitivity, Fig. 3 calibration, Fig. 4 learning curve. Figures are embedded in the body.
- References converted to Springer numbered style, each with a DOI or URL (arXiv DOIs added for [1] and [11]; [10] is an NCHS web page with access date).
- Supplementary material called "Online Resource 1" (and Online Resource 2 for the model card) in the text.
- Abstract spells out NHANES and AUC; Methods 2.3 carries one sentence on AI tools, with details under Statements and Declarations; Online Resource 2 is named in Methods.
- Figure captions describe every legend entry (Fig. 1 rows are the three models; Fig. 2 has no error bars; Fig. 3 lines are logistic regression, Qwen4 raw and Qwen4 Platt; Fig. 4 solid line is logistic regression on the full training set and dashed line is zero-shot Qwen4).
- Supplement retitled "Online Resource 1" with journal line, corresponding e-mail and a full contents paragraph (Tables S1–S30, Figures S1–S4); supplementary figures reordered so they are cited as S1, S2, S3, S4; supplementary figures moved into `Figures/` (no subfolder).
- Model card retitled "Online Resource 2" with journal, title, author, affiliation, ORCID and e-mail.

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

- `Suggested_reviewers_JMS.docx` is a blank template (optional field).
- The ethics statement follows the modal wording of recent NHANES papers: NCHS Research Ethics Review Board approved the NHANES protocols and participants gave written informed consent; the secondary analysis used publicly available, de-identified data, so additional institutional review board approval was not required (Article 32, 2023 Measures). See `ethics_survey_60_NHANES_papers.md`.
- The TRIPOD+AI and TRIPOD-LLM checklists are inside Online Resource 1 as Tables S6 and S7.
