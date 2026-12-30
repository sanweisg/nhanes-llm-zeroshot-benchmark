# -*- coding: utf-8 -*-
"""Restructured main manuscript (v4): 3 tables, 4 figures, full-sample comparison first."""
import os
import pandas as pd, numpy as np
from docx import Document
from docx.shared import Pt, Cm
from docx.enum.text import WD_ALIGN_PARAGRAPH, WD_LINE_SPACING
from docx.enum.table import WD_TABLE_ALIGNMENT
from docx.oxml.ns import qn
from docx.oxml import OxmlElement

BASE = r"C:\Users\Administrator\Documents\deepseek-harness\default-workspace\nhanes_fairness"
PKG = r"C:\Users\Administrator\Desktop\LLM_NHANES_投稿包"
FIG = os.path.join(BASE, "figures_v5")
OUT = os.path.join(PKG, "Manuscript_zero-shot_LLM_NHANES.docx")

ms = pd.read_csv(os.path.join(BASE, "v2_main_summary.csv"))
ci = pd.read_csv(os.path.join(BASE, "v2_auc_ci.csv"))
cal = pd.read_csv(os.path.join(BASE, "v2_calibration.csv"))
slope = pd.read_csv(os.path.join(BASE, "v2_calibration_slope.csv"))
dl = pd.read_csv(os.path.join(BASE, "v2_delong.csv"))
fs = pd.read_csv(os.path.join(BASE, "v2_fullsample_summary.csv"))
fsd = pd.read_csv(os.path.join(BASE, "v2_fullsample_delong.csv"))
brrd = pd.read_csv(os.path.join(BASE, "v2_fullsample_brr_diff.csv"))
exq = pd.read_csv(os.path.join(BASE, "external_2017_qwen_summary.csv")).set_index("outcome")
exm = pd.read_csv(os.path.join(BASE, "external_2017_muse_summary.csv")).set_index("outcome")
ext = pd.read_csv(os.path.join(BASE, "external_2017_traditional.csv"))
exd = pd.read_csv(os.path.join(BASE, "external_2017_delong.csv"))
exmd = pd.read_csv(os.path.join(BASE, "external_2017_muse_delong.csv"))
t1 = pd.read_csv(os.path.join(BASE, "table1_characteristics_v2.csv"))
lc = pd.read_csv(os.path.join(BASE, "v3_learning_curve.csv"))

OUTLAB = {"HTN": "Hypertension", "DIAB": "Diabetes", "DEPR": "Depression"}
O3 = ["HTN", "DIAB", "DEPR"]


def f3(x):
    return f"{x:.3f}"


def f2(x):
    return f"{x:.2f}"


def pc(x):
    return f"{x * 100:.1f}"


def msr(o, m):
    return ms[(ms.outcome == o) & (ms.model == m)].iloc[0]


def fsr(o, m):
    return fs[(fs.outcome == o) & (fs.model == m)].iloc[0]


def cir(o):
    return ci[ci.outcome == o].iloc[0]


def pv(x):
    return "<0.001" if x < 0.001 else f"{x:.3f}"


def drow(o, comp):
    r = dl[(dl.outcome == o) & (dl.comparison == comp)]
    return r.iloc[0] if len(r) else None


def exdrow(o, comp):
    r = exd[(exd.outcome == o) & (exd.comparison == comp)]
    return r.iloc[0] if len(r) else None


def exmdrow(o, comp):
    r = exmd[(exmd.outcome == o) & (exmd.comparison == comp)]
    return r.iloc[0] if len(r) else None


def new_doc():
    d = Document(); sec = d.sections[0]
    sec.page_width, sec.page_height = Cm(21.0), Cm(29.7)
    sec.left_margin = sec.right_margin = Cm(2.0); sec.top_margin = sec.bottom_margin = Cm(2.0)
    st = d.styles['Normal']; st.font.name = 'Times New Roman'; st.font.size = Pt(11)
    st.element.rPr.rFonts.set(qn('w:eastAsia'), '宋体')
    st.paragraph_format.line_spacing_rule = WD_LINE_SPACING.ONE_POINT_FIVE
    st.paragraph_format.space_after = Pt(6)
    return d


def set_run(r, size=11, bold=False, italic=False):
    r.font.name = 'Times New Roman'; r._element.rPr.rFonts.set(qn('w:eastAsia'), '宋体')
    r.font.size = Pt(size); r.bold = bold; r.italic = italic; return r


def para(d, text, size=11, bold=False, italic=False, align=None, indent=True, space_after=6):
    p = d.add_paragraph()
    if align: p.alignment = align
    if indent: p.paragraph_format.first_line_indent = Cm(0.74)
    p.paragraph_format.space_after = Pt(space_after)
    set_run(p.add_run(text), size, bold, italic); return p


def h1(d, text):
    p = d.add_paragraph(); p.paragraph_format.space_before = Pt(12); p.paragraph_format.space_after = Pt(4)
    set_run(p.add_run(text), 12, True); return p


def h2(d, text):
    p = d.add_paragraph(); p.paragraph_format.space_before = Pt(8); p.paragraph_format.space_after = Pt(3)
    set_run(p.add_run(text), 11, True, True); return p


def borders(cell, top=None, bottom=None):
    tcPr = cell._tc.get_or_add_tcPr()
    b = tcPr.find(qn('w:tcBorders'))
    if b is None:
        b = OxmlElement('w:tcBorders'); tcPr.append(b)
    for edge, sz in (("top", top), ("bottom", bottom)):
        if sz is not None:
            e = OxmlElement(f'w:{edge}'); e.set(qn('w:val'), 'single'); e.set(qn('w:sz'), str(sz))
            e.set(qn('w:space'), '0'); e.set(qn('w:color'), '000000'); b.append(e)


def table(d, df, caption, note=None, fs_=8.0, first_left=True):
    cp = d.add_paragraph(); cp.paragraph_format.space_before = Pt(8); cp.paragraph_format.space_after = Pt(3)
    set_run(cp.add_run(caption), 9.5, True)
    t = d.add_table(rows=len(df) + 1, cols=len(df.columns)); t.alignment = WD_TABLE_ALIGNMENT.CENTER
    for j, c in enumerate(df.columns):
        cell = t.cell(0, j); cell.text = ''; p = cell.paragraphs[0]; p.alignment = WD_ALIGN_PARAGRAPH.CENTER
        set_run(p.add_run(str(c)), fs_, True)
    for i, (_, row) in enumerate(df.iterrows()):
        for j, v in enumerate(row):
            cell = t.cell(i + 1, j); cell.text = ''; p = cell.paragraphs[0]
            p.alignment = WD_ALIGN_PARAGRAPH.LEFT if (j == 0 and first_left) else WD_ALIGN_PARAGRAPH.CENTER
            set_run(p.add_run(str(v)), fs_)
    for j in range(len(df.columns)):
        borders(t.cell(0, j), top=12, bottom=6); borders(t.cell(len(df), j), bottom=12)
    if note:
        np_ = d.add_paragraph(); np_.paragraph_format.space_before = Pt(2)
        set_run(np_.add_run(note), 8.0, italic=True)


def figure(d, path, caption, w=15.5):
    p = d.add_paragraph(); p.alignment = WD_ALIGN_PARAGRAPH.CENTER
    p.add_run().add_picture(path, width=Cm(w))
    cp = d.add_paragraph(); cp.paragraph_format.space_after = Pt(8); set_run(cp.add_run(caption), 9.0)


d = new_doc()

# ---------------- title block ----------------
p = d.add_paragraph(); p.alignment = WD_ALIGN_PARAGRAPH.CENTER
set_run(p.add_run("Discrimination and calibration of zero-shot open-weight language models for predicting chronic conditions from survey data: a benchmark against trained models in NHANES 2021–2023"), 14, True)
p = d.add_paragraph(); p.alignment = WD_ALIGN_PARAGRAPH.CENTER
set_run(p.add_run("Jinlu Yan"), 11.5, True)
p = d.add_paragraph(); p.alignment = WD_ALIGN_PARAGRAPH.CENTER
set_run(p.add_run("School of Public Health, North China University of Science and Technology, Tangshan, Hebei, China"), 10)
p = d.add_paragraph(); p.alignment = WD_ALIGN_PARAGRAPH.CENTER
set_run(p.add_run("ORCID: 0009-0002-5072-3509. Corresponding author: jinlu@stu.ncst.edu.cn"), 10)
p = d.add_paragraph(); p.alignment = WD_ALIGN_PARAGRAPH.CENTER
set_run(p.add_run("Original Research; Tables: 3; Figures: 4"), 9.5, italic=True)

# ---------------- abstract ----------------
h1(d, 'Abstract')
para(d, 'Background: Large language models (LLMs) can turn a survey row into text and return a prediction without task-specific training. Whether such predictions compare with models trained on the same variables, and whether they can be read as risks, is unclear.', 10.5)
para(d, 'Methods: We analysed NHANES 2021–2023 adults for hypertension, diabetes and depression with eight features excluding outcome components. Logistic regression, random forest, XGBoost and LightGBM were trained; Qwen4-35B-A3B answered three zero-shot prompts and Muse-Glimmer-1.5-30B one, scored from Yes/No token probabilities. The primary comparison used the full analytic samples (4,963, 5,005 and 4,440) with survey-weighted AUC and DeLong tests; 300-person test sets carried prompt, calibration and threshold analyses, and NHANES 2017–2018 provided external validation. A learning curve compared zero-shot LLMs with logistic regression trained on 50–2,000 labelled respondents.', 10.5)
para(d, 'Results: On the full samples, Qwen4 reached AUC 0.737, 0.737 and 0.657 against 0.767, 0.792 and 0.701 for logistic regression (differences 0.030, 0.055 and 0.044; p < 0.001 for all); survey-weighted AUC gave the same ordering. On the test sets Qwen4 reached 0.748, 0.771 and 0.664 (difference from logistic regression p = 0.160, 0.299 and 0.006), and in 2017–2018 0.750, 0.653 and 0.646 against 0.801, 0.740 and 0.712. Qwen4 over-classified positive cases (64.0%, 25.0% and 20.3% against 55.0%, 16.3% and 12.7%) with calibration slopes 0.20, 0.26 and 0.15; Platt scaling lowered Brier scores from 0.261, 0.175 and 0.198 to 0.207, 0.118 and 0.107 without changing AUC. Logistic regression trained on 300 labelled respondents matched zero-shot Qwen4.', 10.5)
para(d, 'Conclusions: Zero-shot LLMs ranked respondents slightly worse than trained models and their probabilities were miscalibrated. Calibration corrected the level of predicted risk but not the ranking; trained models remain the default.', 10.5)
para(d, 'Keywords: large language models; zero-shot prediction; NHANES; calibration; clinical prediction models; benchmark', 10.5, italic=True, indent=False)

# ---------------- 1 Introduction ----------------
h1(d, '1 Introduction')
para(d, 'A large language model (LLM) can read a short text profile and return a prediction without task-specific training [1,2]. This zero-shot use has been proposed for clinical prediction from structured records [2–4], and several studies have compared LLMs with models trained on the same tabular data [1,5,6]. The results do not agree. Some report LLMs close to or above trained models on small tables [1]; others report lower performance than models trained on the same data [5,6], and prompt wording alone can change predicted positive rates substantially [7].')
para(d, 'Three features of these comparisons make them hard to read. Most use clinical cohorts or benchmark tables rather than a national probability survey, so the analysis is unweighted and outcome definitions differ between studies. LLM answers are often scored as yes/no strings, so a model that ranks well but answers at an unfavourable threshold looks worse than it is; token probabilities give a continuous score and allow calibration to be examined separately [8,9]. And few studies report how many labelled respondents a trained model would need to match the zero-shot LLM, which is what a user has to trade against.')
para(d, 'The National Health and Nutrition Examination Survey (NHANES) is a useful test case: a stratified multistage probability sample of the US population [10] with outcomes defined from measurements and short questionnaires, and eight variables that can be written as a short profile. Machine-learning analyses of NHANES are common [11–15], and that literature stresses that survey weights and design variables matter for estimation [16,17]. Whether a general-purpose LLM can predict an individual survey outcome zero-shot, and whether its scores behave like risks, has not been examined in this setting.')
para(d, 'We compared two open-weight LLMs (Qwen4-35B-A3B and Muse-Glimmer-1.5-30B) with four trained models for hypertension, diabetes and depression on NHANES 2021–2023, using eight features that exclude outcome components. The primary comparison used the full analytic samples with survey weights; a 300-person test set per outcome carried prompt, calibration and threshold analyses; NHANES 2017–2018 provided an external check. We also compared zero-shot LLMs with logistic regression trained on 50–2,000 labelled respondents to ask how much labelled data the LLM replaces.')

# ---------------- 2 Methods ----------------
h1(d, '2 Methods')
h2(d, '2.1 Data and outcomes')
para(d, 'We used the 2021–2023 cycle of NHANES [10] (files DEMO_L, BPXO_L, BMX_L, GHB_L, DIQ_L, DPQ_L, BPQ_L and SMQ_L), a stratified multistage probability sample of the US non-institutionalised population. We restricted the analysis to adults aged 20 years or older; education is recorded only from age 20 years, and the 273 respondents aged 18–19 years had no education value and were excluded. The examination weight WTMEC2YR was used for weighted estimates.')
para(d, 'Three binary outcomes were defined a priori. Hypertension was a mean systolic blood pressure of at least 130 mmHg or a mean diastolic blood pressure of at least 80 mmHg over the available oscillometric readings, or current antihypertensive medication (BPQ150 = 1). Diabetes was HbA1c of at least 6.5% or a self-reported diagnosis (DIQ010 = 1). Depression was a Patient Health Questionnaire-9 (PHQ-9) score of at least 10; the score was calculated only when all nine items were answered, and respondents with any missing item were treated as missing for this outcome. Missing values on BPQ150 (2021–2023) or BPQ050A (2017–2018) were coded as no antihypertensive use, missing HbA1c as no laboratory evidence of diabetes, and DIQ010 = 3 (borderline) as no self-reported diagnosis.')
para(d, 'The eight features were age, sex, race/ethnicity (five categories), education (five categories), income-to-poverty ratio, body mass index, waist circumference and current smoking. Current smoking was defined as smoking every day or some days (SMQ040 = 1 or 2) among respondents who had smoked at least 100 cigarettes in life (SMQ020 = 1); former and never smokers were coded as non-current. HbA1c was not used as a predictor because it is part of the diabetes definition; blood pressure, antihypertensive use and PHQ-9 items were likewise excluded, so no outcome component appears among the predictors. Respondents with missing values on the eight features or on the outcome were excluded from the analysis of that outcome (Table 1).')

h2(d, '2.2 Data split and trained models')
para(d, 'For each outcome, 300 respondents were drawn at random from the analytic sample with stratification by outcome (seed 42) to form a test set; the remaining respondents formed the training set. Four models were trained on the same eight features: logistic regression with standardised numeric variables and one-hot encoded categorical variables, random forest (300 trees, maximum depth 8, minimum leaf size 20), XGBoost and LightGBM (300 trees, maximum depth 4, learning rate 0.05, row and column subsampling 0.8). No resampling was applied for class imbalance. An all-negative classifier and two deterministic diabetes rules (HbA1c ≥6.5%; HbA1c ≥6.5% or self-report) were added as reference points. The full test-set metrics are given in Supplementary Table S1.')

h2(d, '2.3 Large language models and scoring')
para(d, 'Both LLMs were run locally through llama.cpp (build b13435, context size 4096 tokens) on a single consumer GPU (NVIDIA GeForce RTX 4080 Laptop, 12 GB); each call took about 0.9 s for Qwen4-35B-A3B and 27 s for Muse-Glimmer-1.5-30B, and no API costs were incurred. Qwen4-35B-A3B (UD-IQ4_XS) was queried with thinking disabled, temperature 0 and at most 4 output tokens. Muse-Glimmer-1.5-30B (UD-Q3_K_XL) was queried with reasoning effort low, temperature 0 and at most 600 tokens; one truncated response was re-run at 900. Answers were normalised before parsing: Qwen4 was coded positive if its first word was “Yes”, and Muse, whose answers contain a short reasoning trace, by the last “Yes” or “No” token. The server returned the log-probabilities of the top 10 candidate tokens at the token carrying the answer for Qwen4, and the top 20 at the Yes/No token for Muse. Because 1,100 of the 2,700 test answers were wrapped in Markdown asterisks, their Yes/No probability was read in a repeat call with the identical prompt; for 68 of the 520 few-shot answers the repeat returned the opposite answer; each of the 68 was then re-queried up to 16 times with the identical prompt, none reproduced the first-run answer, and the first repeat answer was used. The score was exp(log p_Yes) / [exp(log p_Yes) + exp(log p_No)].')
para(d, 'Each respondent profile was written as eight lines of text. Qwen4 received three prompt formats: a basic prompt asking whether the person has the outcome and requesting one word; a definition prompt adding the outcome criteria; and a few-shot prompt with four labelled profiles drawn from the training set (two positive, two negative, seed 42). Muse received the basic prompt. The prompt texts are in Appendix A.')

h2(d, '2.4 Metrics and statistical analysis')
para(d, 'We report AUC, survey-weighted AUC (using WTMEC2YR), Brier score and the proportion classified positive (the model’s own Yes/No answer for the LLMs; a predicted probability of at least 0.5 for the trained models). AUC and Brier score use the continuous score; accuracy, balanced accuracy, sensitivity, specificity and MCC use the binary answer. AUC 95% confidence intervals (CIs) were obtained from 2,000 bootstrap resamples of the 300-person test set; differences in AUC between logistic regression and each LLM, and between the two LLMs, used the same resamples and the DeLong test.')
para(d, 'Calibration of the Qwen4 basic-prompt scores was assessed with Platt scaling fitted on a separate calibration sample of 300 respondents drawn from the training set (seed 43, stratified by outcome) and applied unchanged to the test set. That sample was part of the data used to fit the trained models, was disjoint from the test set, and served only to estimate the Platt parameters; because the transform is monotone, AUC is unchanged by construction. Calibration intercept, slope and calibration-in-the-large were estimated by regressing the outcome on the logit of the predicted probability. For threshold choice, the Youden threshold was selected on the training set for the trained models and on the calibration sample for Qwen4. Analyses used Python 3.12 (pandas 2.3, scikit-learn 1.9, XGBoost 3.4, LightGBM 4.7) and R 4.6.1 (ggplot2 4.0.3).')

h2(d, '2.5 External validation')
para(d, 'NHANES 2017–2018 (cycle J; files DEMO_J, BPX_J, BMX_J, GHB_J, DIQ_J, DPQ_J, BPQ_J and SMQ_J) served as an external validation sample from a different cycle of the same survey. Outcomes and features were defined as in Section 2.1, with two changes forced by the cycle: blood pressure came from the auscultatory readings (BPX_J, mean of up to three readings) and antihypertensive use was BPQ050A = 1. For each outcome, 300 respondents were drawn at random, stratified by outcome (seed 42). The trained models fitted on the 2021–2023 training set were applied unchanged, and Qwen4-35B and Muse-30B answered the basic prompt zero-shot; no model was refitted. AUC 95% CIs came from 2,000 bootstrap resamples and AUC differences from the DeLong test.')

h2(d, '2.6 Full-sample evaluation and learning curve')
para(d, 'The primary comparison used the full analytic samples. Qwen4-35B answered the basic prompt for every respondent in each analytic sample (4,963, 5,005 and 4,440; 14,408 calls). Trained models were evaluated with five-fold cross-validated out-of-fold predictions on the same respondents. Paired AUC differences used the DeLong test on the full samples. Survey-weighted AUC was computed with WTMEC2YR, and 95% CIs for weighted AUC and for paired differences in weighted AUC came from balanced repeated replication (64 replicates, Fay coefficient 0.5, strata SDMVSTRA, primary sampling units SDMVPSU).')
para(d, 'To ask how much labelled data a zero-shot LLM replaces, logistic regression was trained on n = 50, 100, 200, 300, 500, 1,000 or 2,000 respondents drawn at random from the 2021–2023 training set (20 draws per n, stratified by outcome, the same preprocessing as in Section 2.2) and evaluated on the same 300-person test set; the Qwen4 zero-shot AUC and the full-sample logistic AUC are shown for reference.')

h2(d, '2.7 Sensitivity analyses')
para(d, 'Adding HbA1c to the diabetes predictors was examined on the 292 test respondents with HbA1c measured, with all models refitted or re-queried on that subset. In the full diabetes sample, respondents with missing HbA1c and no self-reported diagnosis (n = 181), whose outcome rests on a missing laboratory value, were excluded in a further analysis; the four trained models were refitted on the remaining training set, Qwen4 and Muse answers were reused, and the analysis was repeated on the full sample (n = 4,824, five-fold out-of-fold predictions) and on the 292 remaining test respondents. Few-shot stability used two further random example sets (seeds 101 and 202). Two 8B models (Qwen3-8B, Llama-3.1-8B-Instruct; Q4_K_M) received the basic prompt on the 300-person test sets. Twenty random 300-person test splits (seeds 0–19) were used to check the dependence of the trained models on the split. Decision curves and subgroup analyses are reported in the supplement.')

# ---------------- 3 Results ----------------
h1(d, '3 Results')
h2(d, '3.1 Sample characteristics')
para(d, 'The analytic sample comprised 4,963 respondents for hypertension, 5,005 for diabetes and 4,440 for depression. Weighted mean age was about 49 years, 51% were female, and 62–65% were non-Hispanic White. Current smoking was 14.8–15.0% by weight. Weighted prevalence was 49.1% for hypertension, 13.2% for diabetes and 12.1% for depression; the corresponding unweighted prevalences were 55.0%, 16.2% and 12.5% (Table 1). The test sets contained 165, 49 and 38 positive respondents, respectively.')

h2(d, '3.2 Discrimination on the full analytic samples')
h_fs_q = [fsr(o, 'Qwen4-35B') for o in O3]
h_fs_l = [fsr(o, 'Logistic') for o in O3]
para(d, 'Table 3 and Figure 1B give the primary comparison. On the full analytic samples, Qwen4 reached AUC 0.737 (95% CI 0.723–0.750) for hypertension, 0.737 (0.719–0.755) for diabetes and 0.657 (0.633–0.682) for depression, against 0.767 (0.755–0.780), 0.792 (0.776–0.807) and 0.701 (0.679–0.724) for logistic regression; the other trained models reached 0.749–0.761, 0.781–0.791 and 0.663–0.698. Qwen4 was below logistic regression for every outcome (differences 0.030, 0.055 and 0.044; DeLong p < 0.001 for each). Survey-weighted AUC gave the same ordering (0.747, 0.764 and 0.639 for Qwen4 against 0.780, 0.812 and 0.681 for logistic regression), with paired differences of −0.034 (95% CI −0.044 to −0.023), −0.048 (−0.063 to −0.032) and −0.042 (−0.064 to −0.020) from balanced repeated replication.')
para(d, 'Qwen4 answered positive for 61.4%, 25.8% and 16.7% of the full samples against observed prevalences of 55.0%, 16.2% and 12.5%, and its Brier scores were 0.263, 0.206 and 0.173 against 0.193, 0.117 and 0.104 for logistic regression. Balanced accuracy at the binary answer was 0.681, 0.639 and 0.595 for Qwen4 and 0.702, 0.552 and 0.505 for logistic regression; the trained models answered positive for 60.6%, 4.0% and 0.3% of respondents.')

h2(d, '3.3 Test-set evaluation and prompt sensitivity')
para(d, 'On the 300-person test sets (Table 2, Figure 1A), Qwen4 with the basic prompt reached AUC 0.748, 0.771 and 0.664, and Muse reached 0.668, 0.747 and 0.676. The AUC difference from logistic regression was 0.024 (95% CI −0.011 to 0.059; p = 0.160) for hypertension and 0.028 (−0.025 to 0.081; p = 0.299) for diabetes, both including zero, and 0.085 (0.029–0.146; p = 0.006) for depression. Qwen4 exceeded Muse for hypertension (0.079, 0.023–0.134; p = 0.003); the differences were 0.024 (−0.046 to 0.093) for diabetes and −0.012 (−0.088 to 0.065) for depression. The same 300-person test set therefore could not separate Qwen4 from logistic regression for two of the three outcomes, while the full samples could, which is a question of power rather than of a different pattern (Section 3.2).')
para(d, 'Prompt wording changed predicted positive rates far more than AUC (Figure 3; Supplementary Table S2). AUC for hypertension was 0.748 with the basic prompt, 0.749 with the definition and 0.754 with the few-shot prompt; for diabetes 0.771, 0.779 and 0.735; for depression 0.664, 0.700 and 0.741. The definition prompt raised the predicted positive rate to 86.0% for hypertension and 50.3% for depression, against observed 55.0% and 12.7%; the few-shot prompt gave 61.7% and 29.3%. For diabetes, the definition prompt raised the positive rate from 25.0% to 40.7% and the few-shot prompt to 52.7%. No prompt format brought Qwen4 above logistic regression on all three outcomes.')

h2(d, '3.4 External validation in NHANES 2017–2018')
para(d, 'The 2017–2018 test sets contained 168, 57 and 26 positive respondents (Table 3, Figure 1C). Logistic regression reached AUC 0.801, 0.740 and 0.712, and the other trained models 0.663–0.792. Qwen4 reached 0.750 (95% CI 0.693–0.804), 0.653 (0.578–0.726) and 0.646 (0.527–0.763); DeLong p against logistic regression was 0.004, <0.001 and 0.159. It classified 61.3%, 28.0% and 20.3% positive against observed 56.0%, 19.0% and 8.7%, with Brier scores 0.270, 0.267 and 0.176. Muse-30B reached 0.656 (0.594–0.720), 0.660 (0.578–0.741) and 0.525 (0.398–0.656); DeLong p against logistic regression was <0.001, 0.017 and 0.004, and against Qwen4 <0.001, 0.804 and 0.035. In the 2017–2018 hypertension test set, 3 respondents with normal blood pressure reported a previous diagnosis (BPQ020 = 1) but had missing BPQ050A and were coded as untreated; excluding them changed AUC from 0.801 to 0.798 for logistic regression, from 0.750 to 0.746 for Qwen4 and from 0.656 to 0.655 for Muse.')

h2(d, '3.5 Calibration of the Qwen4 scores')
para(d, 'Qwen4 over-predicted positive cases for all three outcomes (Figure 2, Table 2). Mean predicted probability was 0.615, 0.255 and 0.217 against observed 0.550, 0.163 and 0.127; Brier scores were 0.261, 0.175 and 0.198, against 0.192, 0.114 and 0.101 for logistic regression. The calibration slope of the raw Qwen4 scores was 0.197, 0.260 and 0.149, against 0.984, 1.015 and 1.230 for logistic regression, and calibration-in-the-large was −1.047, −1.608 and −2.039 (Table S12). Platt scaling fitted on the separate 300-person calibration sample lowered Brier scores to 0.207, 0.118 and 0.107 and moved mean predicted probabilities to 0.561, 0.158 and 0.133, with calibration slopes of 1.035, 1.214 and 1.003; AUC was unchanged (0.748, 0.771 and 0.664).')
para(d, 'Two checks extended calibration beyond the 300-person test sets. In the full analytic samples the raw Qwen4 scores had calibration slopes of 0.188, 0.198 and 0.144 and calibration-in-the-large of 0.000, −1.250 and −1.523, with Brier scores of 0.263, 0.206 and 0.173; Platt scaling fitted by five-fold cross-fitting reduced the Brier scores to 0.204, 0.124 and 0.106 (Table S25). Applying the 2021–2023 calibration parameters unchanged to the 2017–2018 external samples lowered the Brier score from 0.270 to 0.202 for hypertension, from 0.267 to 0.154 for diabetes and from 0.176 to 0.080 for depression, and raised the calibration slopes from 0.186, 0.119 and 0.144 to 0.909, 0.491 and 0.816 (Table S26).')
para(d, 'Decision curves over thresholds 0.05–0.60 agreed with the calibration results (Figure S3, Table S15). Over thresholds 0.20–0.50, mean net benefit was 0.355 for logistic regression, 0.329 for raw Qwen4 and 0.340 after Platt scaling for hypertension; 0.029, −0.004 and 0.027 for diabetes; and 0.005, −0.054 and 0.002 for depression. Raw Qwen4 fell below the treat-none line at 4 of 7 thresholds for diabetes and all 7 for depression, and after Platt scaling at 0, 1 and 1 of 7; Muse-30B had mean net benefit 0.332, −0.028 and −0.050. Calibration therefore moved the LLM score onto the same decision range as logistic regression for hypertension and diabetes but did not recover a benefit in depression.')

h2(d, '3.6 How many labelled respondents does zero-shot Qwen4 replace?')
para(d, 'Figure 4 shows the learning curve on the 300-person test sets. Logistic regression reached AUC 0.758, 0.772 and 0.693 with 300 labelled respondents, 0.764, 0.787 and 0.711 with 500, and 0.772, 0.799 and 0.749 with the full training set, against 0.748, 0.771 and 0.664 for zero-shot Qwen4. With about 300 labelled respondents a logistic model matched or exceeded the zero-shot LLM for all three outcomes: the two were within 0.01 AUC for hypertension (0.758 against 0.748) and diabetes (0.772 against 0.771), and logistic regression was 0.03 higher for depression (0.693 against 0.664). At 100 labels logistic regression was below Qwen4 for hypertension (0.722) and depression (0.643) and close for diabetes (0.749).')

h2(d, '3.7 Sensitivity and subgroup analyses')
para(d, 'When HbA1c was added to the diabetes predictors (292 test respondents with HbA1c available), AUC rose from 0.772 to 0.941 for Qwen4, from 0.746 to 0.813 for Muse and from 0.799 to 0.952 for logistic regression, and the ordering of models did not change; this also serves as a positive control for outcome leakage (Table S8). The two 8B models had lower AUC than the larger models (Qwen3-8B 0.618, 0.704 and 0.616; Llama-3.1-8B-Instruct 0.654, 0.723 and 0.622; Table S10). Across three random few-shot example sets, mean AUC was 0.738 (SD 0.015), 0.764 (0.026) and 0.702 (0.039), and 87.3%, 88.3% and 75.3% of respondents received the same answer under all three sets (Table S9). Across 20 random 300-person splits, mean AUC of logistic regression was 0.776 (SD 0.031), 0.796 (0.027) and 0.716 (0.034); the split used in the main analysis lay within this range (Table S17). Excluding the 181 respondents whose diabetes status rested on a missing HbA1c and no self-report left 4,824 respondents (812 events), and the four trained models were refitted without them. AUC was 0.738 for Qwen4 and 0.793 for logistic regression (survey-weighted 0.766 and 0.812; paired weighted difference −0.046, 95% CI −0.062 to −0.031); on the 292 remaining test respondents logistic regression reached 0.800 and Qwen4 0.772 (DeLong p = 0.285). The ordering of models was unchanged (Tables S27 and S28).')
para(d, 'Subgroup analyses are descriptive and are given in the supplement. Sex differences in balanced accuracy were small (0.544–0.728). For hypertension, Qwen4 was less accurate among respondents with less than high school (0.609, 95% CI 0.460–0.755) or high school education (0.545, 0.432–0.661) than among those with some college or more (0.695, 0.631–0.760); Muse showed the same ordering (0.651, 0.614 and 0.663). The largest distortions appeared in age subgroups (Figure S2, Table S13): among respondents aged 61–80 years, Qwen4 classified 88.3% and Muse 98.5% as hypertensive against an observed 73.7%, Muse classified 55.7% as diabetic against 23.0%, and for depression 22.1% and 27.0% were classified positive against 10.7%.')

# ---------------- 4 Discussion ----------------
h1(d, '4 Discussion')
para(d, 'In three NHANES outcomes, two open-weight LLMs answering zero-shot did not match trained models on the same eight variables. The shortfall was small but consistent on the full samples, where Qwen4 was 0.03–0.06 AUC below logistic regression and survey-weighted AUC gave the same ordering. On the 300-person test sets the same comparison was significant only for depression, which shows how little a single 300-person test set can separate two models whose full-sample difference is 0.03. External validation in 2017–2018 reproduced the ordering for hypertension and diabetes, and Muse-30B was below logistic regression for all three outcomes.')
para(d, 'These results agree with the largest recent comparison of this kind: in a multi-site electronic health record study, locally trained models outperformed LLMs on clinical prediction tasks [6]. One 2026 study in this journal reported the opposite: a large language model assigned ASA physical status from structured perioperative records with higher accuracy than LightGBM [18]. That comparison used a different label, recorded during anaesthesia review, and a clinical sample rather than a probability survey, so it does not test the same question. The opposite claim, that zero-shot LLMs can exceed a fully trained baseline on medical tabular data, came from a setting with small training sets and high-dimensional features [1]; our training sets had 4,000–4,700 respondents and eight features, the regime in which a trained model should be favoured. The direction of the comparison therefore depends on how many labelled respondents are available, which is what the learning curve makes explicit.')
para(d, 'The LLM scores were not usable as probabilities without recalibration. Calibration slopes of 0.15–0.26 mean that a predicted probability of 0.8 should be read as roughly 0.6 in logit terms; mean predicted probabilities were 0.615, 0.255 and 0.217 against observed 0.550, 0.163 and 0.127. Platt scaling on a separate 300-person calibration sample corrected the level and the slope (slopes 1.00–1.21) and lowered Brier scores by 0.05–0.09, while AUC was unchanged. The decision curves show what this buys: raw Qwen4 fell below the treat-none line at most thresholds for diabetes and depression, whereas the recalibrated score sat on the same decision range as logistic regression for hypertension and diabetes. It did not recover a benefit in depression. A calibration sample of a few hundred labelled respondents is therefore a prerequisite for using LLM scores as risks, not an optional refinement [8].')
para(d, 'Prompt wording was a second source of instability. The definition prompt raised the predicted positive rate for hypertension from 64.0% to 86.0% and for depression from 20.3% to 50.3% while AUC changed by 0.001 and 0.036. Few-shot examples moved positive rates by up to 32 percentage points and AUC by 0.015–0.039, and for depression a quarter of respondents received a different answer under the three example sets. A study that reports one prompt, and only AUC, can therefore reach a different conclusion from one that reports another. Reporting the prompt text and the predicted positive rate alongside AUC is the minimum for this literature [7].')
para(d, 'The age subgroup results point to the same mechanism. Among respondents aged 61–80 years, almost all were classified as hypertensive (88.3% for Qwen4, 98.5% for Muse, observed 73.7%) and Muse classified 55.7% as diabetic against 23.0% observed. Because the test set contained 122–137 respondents in this age band these estimates are imprecise, but the direction is consistent with the overall positive-rate bias, and it matters for any use that treats the LLM score as a risk in older adults.')
para(d, 'The learning curve gives the practical answer to how much labelled data the LLM replaces. With about 300 labelled respondents, logistic regression on the same eight features matched zero-shot Qwen4 for hypertension and diabetes and was 0.03 higher for depression. At 100 labels the LLM was competitive for hypertension and depression. A user with a few hundred labelled outcomes and a short feature list therefore has little reason to prefer the LLM; a user with fewer than about 100 labels might, provided the scores are recalibrated. The comparison is specific to eight coarse features and three outcomes, and a richer profile could shift the crossing point in either direction.')
para(d, 'The study has limitations. Prompt, calibration and threshold analyses rest on a single 300-person test set per outcome and are imprecise; the full-sample comparison avoids that problem for discrimination, and a five-fold cross-fitted calibration on the full samples reproduced the low slopes (0.19, 0.20 and 0.14), but the calibration parameters applied to the external sample came from 300 respondents per outcome. Only two large open-weight LLMs, two 8B models, three quantization levels and zero-shot prompting were examined; fine-tuning, retrieval of similar profiles and larger proprietary models may perform differently. The eight features were chosen to be renderable as short text and to avoid outcome components; richer profiles, including laboratory panels and medication lists, were not tested. The HbA1c analysis was restricted to 292 test respondents and not repeated in 2017–2018; the 8B models received the basic prompt only; the full-sample evaluation covered Qwen4 but not Muse. The training-data cutoff of the two LLMs was not reported, so pre-training exposure to NHANES 2021–2023 cannot be excluded; such exposure would favour the LLMs and would not change the direction of the comparison. DeLong tests and bootstrap intervals treat the test set as a simple random sample, and weighted AUC in the test sets uses WTMEC2YR without design-based variance estimation; the full-sample analysis added balanced repeated replication intervals. NHANES is cross-sectional, and no causal claim is made.')

# ---------------- 5 Conclusions ----------------
h1(d, '5 Conclusions')
para(d, 'Open-weight LLMs answering zero-shot ranked respondents slightly worse than logistic regression trained on the same eight survey variables, in the full samples, on 300-person test sets and in an external cycle, and their raw probabilities were miscalibrated. Platt scaling on a few hundred labelled respondents corrected the Brier score and the calibration slope but not the ranking, and a logistic model trained on about 300 labelled respondents matched the zero-shot LLM. For individual-level prediction from structured survey data, trained models remain the default; an LLM score needs a labelled calibration sample before it can be read as a probability.')

# ---------------- Declarations ----------------
h1(d, 'Declarations')
para(d, 'Ethics approval. The NHANES protocol was approved by the National Center for Health Statistics Research Ethics Review Board; the data are publicly available and de-identified. This secondary analysis of public data is exempt from further ethics review.', indent=False)
para(d, 'Consent to participate. Not applicable; the analysis used public, de-identified data.', indent=False)
para(d, 'Consent for publication. Not applicable.', indent=False)
para(d, 'Data availability. NHANES 2021–2023 and 2017–2018 data are available from the National Center for Health Statistics (https://wwwn.cdc.gov/nchs/nhanes/). Analysis code is available at https://github.com/sanweisg/nhanes-llm-zeroshot-benchmark. The derived analytic dataset, test sets, per-respondent model outputs, calibration sample outputs and derived tables are available from the corresponding author on reasonable request and in the same repository.', indent=False)
para(d, 'Code availability. Python 3.12 (pandas 2.3, scikit-learn 1.9, XGBoost 3.4, LightGBM 4.7); R 4.6.1 (ggplot2 4.0.3). Analysis scripts and prompt templates are available at the same repository and from the corresponding author on reasonable request.', indent=False)
para(d, 'Protocol and registration. No separate protocol was prepared for this analysis, and the study was not registered.', indent=False)
para(d, 'Funding. This research received no specific grant from any funding agency in the public, commercial, or not-for-profit sectors.', indent=False)
para(d, 'Acknowledgements. Not applicable.', indent=False)
para(d, 'Conflict of interest. The author declares no competing interests.', indent=False)
para(d, 'Author contributions. Jinlu Yan is the sole author and corresponding author. He specified the research question, supervised the analysis, reviewed all results, and wrote the manuscript.', indent=False)
para(d, 'AI disclosure. AI tools (DeepSeek) were used to help design the analysis, write analysis and figure code, and draft and edit the manuscript; other large language models were used to check the manuscript and code for errors. All outputs, numbers and references were checked by the author, who takes full responsibility for the content of the publication.', indent=False)

# ---------------- References ----------------
h1(d, 'References')
refs = [
 'Grushina, D., Kuvshinova, K., Kostromina, A., Temirkhanov, A., Mitrovic, M., and Simakov, D. (2026). Do you even need more data? Rethinking LLM deployment for label-scarce tabular classification with TabLens. arXiv:2605.24417.',
 'Jiang, L. Y., Liu, X. C., Nejatian, N. P., et al. (2023). Health system-scale language models are all-purpose prediction engines. Nature, 619, 357–362. https://doi.org/10.1038/s41586-023-06160-y',
 'Hager, P., Jungmann, F., Holland, R., et al. (2024). Evaluation and mitigation of the limitations of large language models in clinical decision-making. Nature Medicine, 30, 2613–2622. https://doi.org/10.1038/s41591-024-03097-1',
 'Wornow, M., Xu, Y., Thapa, R., et al. (2023). The shaky foundations of large language models and foundation models for electronic health records. npj Digital Medicine, 6, 135. https://doi.org/10.1038/s41746-023-00879-8',
 'Ghaffarzadeh-Esfahani, M., Ghaffarzadeh-Esfahani, M., Salahi-Niri, A., et al. (2025). Large language models versus classical machine learning performance in COVID-19 mortality prediction using high-dimensional tabular data. Scientific Reports, 15, 42712. https://doi.org/10.1038/s41598-025-26705-7',
 'Brown, K. E., Yan, C., Li, Z., et al. (2025). Large language models are less effective at clinical prediction tasks than locally trained machine learning models. Journal of the American Medical Informatics Association, 32(5), 811–822. https://doi.org/10.1093/jamia/ocaf038',
 'Kuo, J.-R., Chen, G.-Y., Yap, X.-H. V., et al. (2026). Prompt-sensitive decision behavior of large language models in intensive care unit mortality prediction. Journal of Medical Internet Research, 28, e29701. https://doi.org/10.2196/29701',
 'Collins, G. S., Moons, K. G. M., Dhiman, P., et al. (2024). TRIPOD+AI statement: updated guidance for reporting clinical prediction models that use regression or machine learning methods. BMJ, 385, e078378. https://doi.org/10.1136/bmj-2023-078378',
 'Gallifant, J., Afshar, M., Ameen, S., et al. (2025). The TRIPOD-LLM reporting guideline for studies using large language models. Nature Medicine, 31, 60–69. https://doi.org/10.1038/s41591-024-03425-5',
 'National Center for Health Statistics. National Health and Nutrition Examination Survey, 2021–2023. https://wwwn.cdc.gov/nchs/nhanes/',
 'Lundberg, S. M. and Lee, S.-I. (2017). A unified approach to interpreting model predictions. Advances in Neural Information Processing Systems 30, 4765–4774. arXiv:1705.07874.',
 'Lundberg, S. M., Erion, G., Chen, H., et al. (2020). From local explanations to global understanding with explainable AI for trees. Nature Machine Intelligence, 2, 56–67. https://doi.org/10.1038/s42256-019-0138-9',
 'Kim, S., Park, S., and Ryu, Y. (2026). Survey-weighted explainable gradient boosting for regional disparities in PHQ-9-defined depression in Korea: 2024 Korea Community Health Survey. Asian Nursing Research. https://doi.org/10.1016/j.anr.2026.10.004',
 'He, Y. and Ge, H. (2026). Service-access factors add predictive information for lifetime HIV testing among United States adults: a survey-weighted explainable machine-learning study. Frontiers in Public Health, 14, 1954519. https://doi.org/10.3389/fpubh.2026.1954519',
 'Li, S., He, J., Li, F., Jin, C., and Tian, H. (2026). Who is more likely to receive up-to-date lung cancer screening? Identifying key barriers using principal component analysis and SHAP modeling: a weighted cross-sectional analysis of the 2024 BRFSS. Frontiers in Public Health, 14, 1803742. https://doi.org/10.3389/fpubh.2026.1803742',
 'MacNell, N., Feinstein, L., Wilkerson, J., et al. (2023). Implementing machine learning methods with complex survey data: lessons learned on the impacts of accounting sampling weights in gradient boosting. PLOS ONE, 18(1), e0280387. https://doi.org/10.1371/journal.pone.0280387',
 'Dagdoug, M. and Haziza, D. (2026). Machine learning methods for finite-population parameter estimation in survey sampling. Annual Review of Statistics and Its Application. https://doi.org/10.1146/annurev-statistics-042925-080439',
 'Ko, S.-Y., Huang, T.-Y., Huang, M.-S., et al. (2026). Comparative analysis of large language models and machine learning for ASA classification using structured electronic health record data. Journal of Medical Systems, 50, 66. https://doi.org/10.1007/s10916-026-02393-2',
]
for i, r in enumerate(refs, 1):
    para(d, f'[{i}] {r}', 9.5, indent=False, space_after=2)

# ---------------- Tables ----------------
d.add_page_break()
h1(d, 'Tables')

T1 = pd.DataFrame([
    ['Age, years', f"{t1.age[0]:.1f}", f"{t1.age[1]:.1f}", f"{t1.age[2]:.1f}"],
    ['Female, %', f"{t1.female[0]:.1f}", f"{t1.female[1]:.1f}", f"{t1.female[2]:.1f}"],
    ['Non-Hispanic White, %', f"{t1.nhw[0]:.1f}", f"{t1.nhw[1]:.1f}", f"{t1.nhw[2]:.1f}"],
    ['Non-Hispanic Black, %', f"{t1.nhb[0]:.1f}", f"{t1.nhb[1]:.1f}", f"{t1.nhb[2]:.1f}"],
    ['Mexican American, %', f"{t1.mexam[0]:.1f}", f"{t1.mexam[1]:.1f}", f"{t1.mexam[2]:.1f}"],
    ['Other race/ethnicity, %', f"{t1.other[0]:.1f}", f"{t1.other[1]:.1f}", f"{t1.other[2]:.1f}"],
    ['Some college or above, %', f"{t1.college[0]:.1f}", f"{t1.college[1]:.1f}", f"{t1.college[2]:.1f}"],
    ['Income-to-poverty ratio', f"{t1.pir[0]:.1f}", f"{t1.pir[1]:.1f}", f"{t1.pir[2]:.1f}"],
    ['Body mass index, kg/m²', f"{t1.bmi[0]:.1f}", f"{t1.bmi[1]:.1f}", f"{t1.bmi[2]:.1f}"],
    ['Waist circumference, cm', f"{t1.waist[0]:.1f}", f"{t1.waist[1]:.1f}", f"{t1.waist[2]:.1f}"],
    ['Current smoker, %', f"{t1.smoke[0]:.1f}", f"{t1.smoke[1]:.1f}", f"{t1.smoke[2]:.1f}"],
    ['Prevalence, weighted %', f"{t1.prev_w[0]:.1f}", f"{t1.prev_w[1]:.1f}", f"{t1.prev_w[2]:.1f}"],
    ['Prevalence, unweighted %', f"{t1.prev_unw[0]:.1f}", f"{t1.prev_unw[1]:.1f}", f"{t1.prev_unw[2]:.1f}"],
    ['Analytic sample, n', str(int(t1.n[0])), str(int(t1.n[1])), str(int(t1.n[2]))],
], columns=['Characteristic', 'Hypertension', 'Diabetes', 'Depression'])
table(d, T1, 'Table 1. Weighted characteristics of the NHANES 2021–2023 analytic samples.', 'Note. Values are weighted means or percentages using the examination weight WTMEC2YR. Samples exclude respondents with missing values on the eight features or the outcome. Sex and race/ethnicity categories sum to 100%; education is shown as the proportion with some college or above.', fs_=8.4)

# ---- Table 2: test set ----
rows = []
for o in O3:
    for label, mname in [('Logistic regression', 'Logistic'), ('Random forest', 'Random forest'), ('XGBoost', 'XGBoost'), ('LightGBM', 'LightGBM'), ('Qwen4-35B (basic)', 'Qwen4-35B (basic)'), ('Muse-30B', 'Muse-30B (reasoning)')]:
        r = msr(o, mname)
        c = cir(o)
        if label == 'Logistic regression':
            auc_s = f"{c.logistic:.3f} ({c.logistic_lo:.3f}–{c.logistic_hi:.3f})"; d_s = 'Reference'; p_s = '—'
        elif label.startswith('Qwen4'):
            auc_s = f"{c.qwen:.3f} ({c.qwen_lo:.3f}–{c.qwen_hi:.3f})"; d_s = f"{c.log_minus_qwen:.3f} ({c.lq_lo:.3f} to {c.lq_hi:.3f})"
            p_s = pv(drow(o, 'Logistic vs Qwen4').p)
        elif label.startswith('Muse'):
            auc_s = f"{c.muse:.3f} ({c.muse_lo:.3f}–{c.muse_hi:.3f})"; d_s = f"{c.log_minus_muse:.3f} ({c.lm_lo:.3f} to {c.lm_hi:.3f})"
            p_s = pv(drow(o, 'Logistic vs Muse').p)
        else:
            auc_s = f"{r.auc:.3f}"; d_s = '—'; p_s = '—'
        sl = slope[(slope.outcome == o) & (slope.model == {'Qwen4-35B (basic)': 'Qwen4 raw', 'Logistic regression': 'Logistic'}.get(label, 'none'))]
        sl_s = f"{sl.iloc[0].cal_slope:.3f}" if len(sl) else '—'
        rows.append([OUTLAB[o], label, auc_s, d_s, p_s, f"{r.brier:.3f}", sl_s])
T2 = pd.DataFrame(rows, columns=['Outcome', 'Model', 'AUC (95% CI)', 'AUC difference vs logistic (95% CI)', 'DeLong p', 'Brier', 'Calibration slope'])
table(d, T2, 'Table 2. Discrimination and calibration on the 300-person test sets.', 'Note. AUC and Brier score use the continuous score (token probability for LLMs, predicted probability for trained models); the AUC difference is logistic minus the model, so a positive value means the LLM is lower. DeLong p compares the model with logistic regression. The calibration slope is from regressing the outcome on the logit of the predicted probability on the test set; the reference slope is 1. Qwen4 and Muse use the basic prompt; Muse used low reasoning effort. The Qwen4 row uses raw scores; after Platt scaling fitted on a separate 300-person calibration sample the Brier score was 0.207, 0.118 and 0.107, the calibration slope 1.035, 1.214 and 1.003, and AUC was unchanged (Table S2).', fs_=7.4)

# ---- Table 3: full sample and external ----
rows = []
for o in O3:
    for setting in ['Full sample', 'External 2017–2018']:
        for label in (['Logistic regression', 'Qwen4-35B'] if setting == 'Full sample' else ['Logistic regression', 'Qwen4-35B', 'Muse-30B']):
            if setting == 'Full sample':
                if label == 'Logistic regression':
                    r = fsr(o, 'Logistic'); auc_s = f"{r.auc:.3f} ({r.auc_lo:.3f}–{r.auc_hi:.3f})"; d_s = 'Reference'; p_s = '—'
                    w_s = f"{r.auc_w:.3f} ({r.auc_w_lo:.3f}–{r.auc_w_hi:.3f})"
                else:
                    r = fsr(o, 'Qwen4-35B'); auc_s = f"{r.auc:.3f} ({r.auc_lo:.3f}–{r.auc_hi:.3f})"
                    b = brrd[brrd.outcome == o].iloc[0]; d_s = (f"{b['diff']:.3f} ({b.lo:.3f} to {b.hi:.3f})").replace('-', '−')
                    p_s = pv(fsd[(fsd.outcome == o) & (fsd.comparison == 'Logistic vs Qwen4-35B')].iloc[0].p)
                    w_s = f"{r.auc_w:.3f} ({r.auc_w_lo:.3f}–{r.auc_w_hi:.3f})"
                rows.append([OUTLAB[o], 'Full sample', label, auc_s, d_s, p_s, w_s, f"{r.brier:.3f}"])
            else:
                if label == 'Logistic regression':
                    r = ext[(ext.outcome == o) & (ext.model == 'Logistic')].iloc[0]
                    auc_s = f"{r.auc:.3f}"; d_s = 'Reference'; p_s = '—'; w_s = f"{r.auc_w:.3f}"
                elif label == 'Qwen4-35B':
                    r = exq.loc[o]; auc_s = f"{r.auc:.3f} ({r.auc_lo:.3f}–{r.auc_hi:.3f})"
                    p_s = pv(exdrow(o, 'Logistic vs Qwen4').p); d_s = '—'; w_s = '—'
                else:
                    r = exm.loc[o]; auc_s = f"{r.auc:.3f} ({r.auc_lo:.3f}–{r.auc_hi:.3f})"
                    p_s = pv(exmdrow(o, 'Logistic vs Muse').p); d_s = '—'; w_s = '—'
                rows.append([OUTLAB[o], 'External 2017–2018', label, auc_s, d_s, p_s, w_s, f"{r.brier:.3f}"])
T3 = pd.DataFrame(rows, columns=['Outcome', 'Setting', 'Model', 'AUC (95% CI)', 'Weighted AUC difference vs logistic (95% CI)', 'DeLong p vs logistic', 'Survey-weighted AUC (95% CI)', 'Brier'])
table(d, T3, 'Table 3. Discrimination in the full analytic samples and in the external NHANES 2017–2018 sample.', 'Note. Full sample: Qwen4-35B answered the basic prompt for every respondent; trained models are five-fold cross-validated out-of-fold predictions; differences and CIs for weighted AUC are paired and come from balanced repeated replication (64 replicates, Fay 0.5). External: trained models were applied unchanged and Qwen4-35B and Muse-30B answered the basic prompt; weighted AUC and paired differences were not estimated for the external test sets. The external test sets contained 168, 57 and 26 positive respondents. Muse-30B was not evaluated on the full samples.', fs_=7.2)

# ---------------- Figures ----------------
d.add_page_break()
h1(d, 'Figures')
figure(d, os.path.join(FIG, "Figure1_auc_settings_preview.png"),
       'Figure 1. AUC in the three evaluation settings. (A) 300-person test sets; (B) full analytic samples; (C) external NHANES 2017–2018 sample. Points are AUC and bars are 95% confidence intervals (bootstrap for the test sets; out-of-fold DeLong for the full samples; bootstrap for the external sample). Muse-30B was not evaluated on the full samples and no weighted AUC was estimated in the external test sets.', 15.8)
figure(d, os.path.join(FIG, "Figure2_calibration_preview.png"),
       'Figure 2. Calibration of Qwen4-35B basic-prompt scores on the 300-person test sets. Points are quintiles of predicted probability; the diagonal is perfect calibration. Platt scaling was fitted on a separate 300-person calibration sample drawn from the training set.', 15.8)
figure(d, os.path.join(FIG, "Figure3_prompt_sensitivity_preview.png"),
       'Figure 3. Prompt sensitivity of Qwen4-35B. (A) AUC and (B) proportion classified positive under the basic, definition and few-shot prompts; dashed lines in (B) are observed prevalence. The definition prompt states the outcome criteria; the few-shot prompt contains four labelled profiles from the training set.', 15.0)
figure(d, os.path.join(FIG, "Figure4_learning_curve_preview.png"),
       'Figure 4. Learning curve of logistic regression on the 300-person test sets. Points are mean AUC over 20 random draws of n labelled respondents from the training set; bars are ±1 SD. Solid line, logistic regression fitted on the full training set; dashed line, zero-shot Qwen4-35B (basic prompt).', 15.8)

# ---------------- Appendix A ----------------
h1(d, 'Appendix A. Prompt templates')
para(d, 'Basic prompt: “You are a health survey assistant. Based on the respondent profile below, predict whether this person has {hypertension|diabetes|depression}. Reply with exactly one word: Yes or No.” followed by the eight-line profile and “Answer:”.', indent=False)
para(d, 'Definition prompt: as the basic prompt, with “Use the following definition: {outcome definition}.” inserted before the reply instruction.', indent=False)
para(d, 'Few-shot prompt: as the basic prompt, preceded by four labelled profiles (“Profile: … Answer: Yes/No”) drawn from the training set, two positive and two negative.', indent=False)
para(d, 'Profile format: Age; Sex; Race/ethnicity; Education; Income-to-poverty ratio; BMI; Waist circumference; Current smoker.', indent=False)

d.save(OUT)
print("v4 manuscript saved", OUT)
