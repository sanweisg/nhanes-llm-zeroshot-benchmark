# -*- coding: utf-8 -*-
"""Restructured main manuscript (v4): 3 tables, 4 figures, full-sample comparison first."""
import os
import re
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
fsm = pd.read_csv(os.path.join(BASE, "v3_fullsample_muse_summary.csv"))
fsmd = pd.read_csv(os.path.join(BASE, "v3_fullsample_muse_delong.csv"))
brrm = pd.read_csv(os.path.join(BASE, "v3_fullsample_muse_brr_diff.csv"))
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
    st = d.styles['Normal']; st.font.name = 'Times New Roman'; st.font.size = Pt(10)
    st.element.rPr.rFonts.set(qn('w:eastAsia'), '宋体')
    st.paragraph_format.line_spacing_rule = WD_LINE_SPACING.ONE_POINT_FIVE
    st.paragraph_format.space_after = Pt(6)
    return d


def set_run(r, size=10, bold=False, italic=False):
    r.font.name = 'Times New Roman'; r._element.rPr.rFonts.set(qn('w:eastAsia'), '宋体')
    r.font.size = Pt(size); r.bold = bold; r.italic = italic; return r


def para(d, text, size=10, bold=False, italic=False, align=None, indent=True, space_after=6):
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
    cp = d.add_paragraph(); cp.paragraph_format.space_after = Pt(8)
    m = re.match(r'(?:Figure|Fig\.)\s*(\d+)\.?\s*(.*?)\.?$', caption.strip())
    if m:
        set_run(cp.add_run('Fig. ' + m.group(1)), 9.0, True)
        set_run(cp.add_run(' ' + m.group(2)), 9.0)
    else:
        set_run(cp.add_run(caption), 9.0)



def add_page_numbers(d):
    for sec in d.sections:
        footer = sec.footer
        fp = footer.paragraphs[0] if footer.paragraphs else footer.add_paragraph()
        fp.alignment = WD_ALIGN_PARAGRAPH.CENTER
        run = fp.add_run()
        set_run(run, 9.0)
        fld = OxmlElement('w:fldSimple'); fld.set(qn('w:instr'), ' PAGE ')
        r = OxmlElement('w:r'); t = OxmlElement('w:t'); t.text = '1'; r.append(t); fld.append(r)
        fp._p.append(fld)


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
para(d, 'Background: Large language models (LLMs) can turn a survey row into text and return a prediction without training. Whether they match models trained on the same variables, and behave like risks, is unclear.', 10)
para(d, 'Methods: We analysed adults in the National Health and Nutrition Examination Survey (NHANES) 2021–2023 for hypertension, diabetes and depression with eight features excluding outcome components. Logistic regression, random forest, XGBoost and LightGBM were trained; Qwen4-35B-A3B answered three zero-shot prompts and Muse-Glimmer-1.5-30B one, scored from token probabilities. Full analytic samples (4,963, 5,005, 4,440) carried the primary comparison with survey-weighted area under the curve (AUC); 300-person test sets carried prompt, calibration and threshold analyses; NHANES 2017–2018 provided external validation.', 10)
para(d, 'Results: On the full samples, Qwen4 reached AUC 0.737, 0.737, 0.657 and Muse 0.699, 0.690, 0.637 against 0.767, 0.792, 0.701 for logistic regression (p < 0.001 each); survey-weighted AUC agreed. On the test sets, Qwen4 reached 0.748, 0.771, 0.664, Muse 0.668, 0.747, 0.676; Qwen4 differed from logistic regression only for depression (p = 0.160, 0.299, 0.006), Muse only for hypertension (p < 0.001, 0.130, 0.123). In 2017–2018 the ordering was similar (0.750, 0.653, 0.646 against 0.801, 0.740, 0.712). Qwen4 over-classified positives (64.0%, 25.0%, 20.3% against 55.0%, 16.3%, 12.7%); Platt scaling lowered Brier scores from 0.261, 0.175, 0.198 to 0.207, 0.118, 0.107 without changing AUC. Logistic regression on 300 labels matched Qwen4.', 10)
para(d, 'Conclusions: Zero-shot LLMs ranked respondents slightly worse than trained models and were miscalibrated; calibration corrected the risk level but not the ranking. Trained models remain the default.', 10)
para(d, 'Keywords: large language models; zero-shot prediction; NHANES; calibration; clinical prediction models; benchmark', 10.5, italic=True, indent=False)

# ---------------- 1 Introduction ----------------
h1(d, '1 Introduction')
para(d, 'A large language model (LLM) can read a short text profile and return a prediction without task-specific training [1,2]. This zero-shot use has been proposed for clinical prediction from structured records [2–4], and several studies have compared LLMs with models trained on the same tabular data [1,5,6]. The results do not agree. Some report LLMs close to or above trained models on small tables [1]; others report lower performance than models trained on the same data [5,6], and prompt wording alone can change predicted positive rates substantially [7].')
para(d, 'Three features of these comparisons bear on deployment and make them hard to read. Most use clinical cohorts or benchmark tables rather than a national probability survey, so the analysis is unweighted and outcome definitions differ between studies. LLM answers are often scored as yes/no strings, so a model that ranks well but answers at an unfavourable threshold looks worse than it is; token probabilities give a continuous score and allow calibration to be examined separately. Few studies report how many labelled respondents a trained model would need to match the zero-shot LLM. Reporting follows TRIPOD+AI [8] and TRIPOD-LLM [9].')
para(d, 'The National Health and Nutrition Examination Survey (NHANES) is a useful test case: a stratified multistage probability sample of the US population [10] with outcomes defined from measurements and short questionnaires, and eight variables that can be written as a short profile. Machine-learning analyses of national survey data are common [11–15], and that literature stresses that survey weights and design variables matter [16,17]. We therefore asked whether a general-purpose LLM can predict an individual survey outcome zero-shot, and whether its scores behave like risks.')
para(d, 'We compared two open-weight LLMs (Qwen4-35B-A3B and Muse-Glimmer-1.5-30B) with four trained models for hypertension, diabetes and depression on NHANES 2021–2023, using eight features that exclude outcome components. The primary comparison used the full analytic samples with survey weights; a 300-person test set per outcome carried prompt, calibration and threshold analyses; NHANES 2017–2018 provided an external check. We also compared zero-shot LLMs with logistic regression trained on 50–2,000 labelled respondents.')

# ---------------- 2 Methods ----------------
h1(d, '2 Methods')
h2(d, '2.1 Data and outcomes')
para(d, 'We used the 2021–2023 cycle of NHANES [10] (files DEMO_L, BPXO_L, BMX_L, GHB_L, DIQ_L, DPQ_L, BPQ_L and SMQ_L), a stratified multistage probability sample of the US non-institutionalised population. We restricted the analysis to adults aged 20 years or older; the 273 respondents aged 18–19 years had no education value and were excluded. The examination weight WTMEC2YR was used for weighted estimates.')
para(d, 'Three binary outcomes were defined a priori. Hypertension was a mean systolic blood pressure of at least 130 mmHg or a mean diastolic blood pressure of at least 80 mmHg over the available oscillometric readings, or current antihypertensive medication (BPQ150 = 1). Diabetes was HbA1c of at least 6.5% or a self-reported diagnosis (DIQ010 = 1). Depression was a Patient Health Questionnaire-9 (PHQ-9) score of at least 10; the score was calculated only when all nine items were answered, and respondents with any missing item were treated as missing for this outcome. Missing BPQ150 or BPQ050A was coded as no antihypertensive use, missing HbA1c as no laboratory evidence of diabetes, and DIQ010 = 3 as no self-reported diagnosis.')
para(d, 'The eight features were age, sex, race/ethnicity (five categories), education (five categories), income-to-poverty ratio, body mass index, waist circumference and current smoking. Current smoking was defined as smoking every day or some days (SMQ040 = 1 or 2) among respondents who had smoked at least 100 cigarettes in life (SMQ020 = 1); former and never smokers were coded as non-current. HbA1c was not used as a predictor because it is part of the diabetes definition; blood pressure, antihypertensive use and PHQ-9 items were likewise excluded, so no outcome component appears among the predictors. Respondents with missing values on the eight features or on the outcome were excluded from the analysis of that outcome (Table 1).')

h2(d, '2.2 Data split and trained models')
para(d, 'For each outcome, 300 respondents were drawn at random from the analytic sample with stratification by outcome (seed 42) to form a test set; the remaining respondents formed the training set. Four models were trained on the same eight features: logistic regression with standardised numeric variables and one-hot encoded categorical variables, random forest (300 trees, maximum depth 8, minimum leaf size 20), XGBoost and LightGBM (300 trees, maximum depth 4, learning rate 0.05, row and column subsampling 0.8). Class imbalance was not resampled. An all-negative classifier and two deterministic diabetes rules (HbA1c ≥6.5%; HbA1c ≥6.5% or self-report) were added as reference points. Full performance metrics of Qwen4-35B for every outcome–prompt combination are in Table S1, and those of all models on the test sets in Table S22.')

h2(d, '2.3 Large language models and scoring')
para(d, 'Both LLMs ran through llama.cpp (build b13435, context 4096 tokens) on one GPU (NVIDIA GeForce RTX 4080 Laptop, 12 GB); each call took about 0.9 s for Qwen4-35B-A3B and 27 s for Muse-Glimmer-1.5-30B. Muse-30B was also run on a rented NVIDIA RTX 5090 (32 GB) with the same build and sampling settings, for the full samples and for one repeat of the test sets. Qwen4 (UD-IQ4_XS) ran with thinking disabled, temperature 0 and at most 4 tokens; Muse (UD-Q3_K_XL) with reasoning effort low, temperature 0 and at most 600 tokens; one truncated Muse response was re-run at 900 tokens. Qwen4 was coded positive if its first word was “Yes”, and Muse by the last “Yes” or “No”. The server returned the log-probabilities of the top 10 candidate tokens at the Yes/No answer token for Qwen4 and the top 20 for Muse; the score was exp(log p_Yes) / [exp(log p_Yes) + exp(log p_No)]. Because 1,100 of the 2,700 test answers were wrapped in Markdown asterisks, their Yes/No probability was read in a repeat call; for 68 of the 520 few-shot answers the repeat returned the opposite answer, each was re-queried up to 16 times, none reproduced the first-run answer, and the first repeat answer was used.')
para(d, 'Each respondent profile was written as eight lines of text. Qwen4 received three prompt formats: a basic prompt asking whether the person has the outcome and requesting one word; a definition prompt adding the outcome criteria; and a few-shot prompt with four labelled profiles drawn from the training set (two positive, two negative, seed 42). Muse received the basic prompt. The prompt texts are in Online Resource 1. AI tools were used to design the analysis, write code and edit the text (details under Statements and Declarations). Online Resource 2 holds the model card and dataset datasheet.')

h2(d, '2.4 Metrics and statistical analysis')
para(d, 'We report AUC, survey-weighted AUC (using WTMEC2YR), Brier score and the proportion classified positive (the model’s own Yes/No answer for the LLMs; a predicted probability of at least 0.5 for the trained models). AUC and Brier score use the continuous score; accuracy, balanced accuracy, sensitivity, specificity and MCC use the binary answer. AUC 95% confidence intervals (CIs) were obtained from 2,000 bootstrap resamples of the 300-person test set; differences in AUC between logistic regression and each LLM, and between the two LLMs, used the same resamples and the DeLong test. P values are descriptive and were not adjusted for multiple comparisons; the three outcomes were pre-specified.')
para(d, 'Calibration of the Qwen4 basic-prompt scores was assessed with Platt scaling fitted on a separate calibration sample of 300 respondents drawn from the training set (seed 43, stratified by outcome) and applied unchanged to the test set. The sample was disjoint from the test set and used only to estimate the Platt parameters; being monotone, the transform leaves AUC unchanged. Calibration intercept, slope and calibration-in-the-large were estimated by regressing the outcome on the logit of the predicted probability. Youden thresholds were chosen on the training set for trained models and on the calibration sample for Qwen4. Reporting checklists are in Online Resource 1 (Tables S6 and S7). Analyses used Python 3.12 (pandas 2.3, scikit-learn 1.9, XGBoost 3.4, LightGBM 4.7) and R 4.6.1 (ggplot2 4.0.3).')

h2(d, '2.5 External validation')
para(d, 'NHANES 2017–2018 (cycle J; DEMO_J, BPX_J, BMX_J, GHB_J, DIQ_J, DPQ_J, BPQ_J, SMQ_J) served as an external sample from a different cycle. Outcomes and features were defined as in Section 2.1, with two changes forced by the cycle: blood pressure came from auscultatory readings (BPX_J, mean of up to three) and antihypertensive use was BPQ050A = 1. For each outcome, 300 respondents were drawn at random, stratified by outcome (seed 42). Trained models fitted on 2021–2023 were applied unchanged, and Qwen4-35B and Muse-30B answered the basic prompt zero-shot; no model was refitted. AUC 95% CIs came from 2,000 bootstrap resamples and AUC differences from the DeLong test.')

h2(d, '2.6 Full-sample evaluation and learning curve')
para(d, 'The primary comparison used the full analytic samples. Qwen4-35B and Muse-30B each answered the basic prompt for every respondent (4,963, 5,005 and 4,440; 14,408 calls per model), and trained models were evaluated with five-fold out-of-fold predictions on the same respondents. Paired AUC differences used the DeLong test. Survey-weighted AUC used WTMEC2YR, and 95% CIs for weighted AUC and paired differences came from balanced repeated replication (64 replicates, Fay 0.5, strata SDMVSTRA, PSU SDMVPSU).')
para(d, 'To ask how much labelled data a zero-shot LLM replaces, logistic regression was trained on n = 50, 100, 200, 300, 500, 1,000 or 2,000 respondents drawn at random from the 2021–2023 training set (20 draws per n, stratified by outcome, the same preprocessing as in Section 2.2) and evaluated on the same 300-person test set; Qwen4 and full-sample logistic AUC are shown for reference.')

h2(d, '2.7 Sensitivity analyses')
para(d, 'Adding HbA1c to the diabetes predictors was examined on the 292 test respondents with HbA1c measured, with all models refitted or re-queried. In the full diabetes sample, respondents with missing HbA1c and no self-reported diagnosis (n = 181) were excluded; the four trained models were refitted without them, LLM answers were reused, and the analysis was repeated on the full sample (n = 4,824, five-fold out-of-fold predictions) and the 292 remaining test respondents. Few-shot stability used two further example sets (seeds 101, 202); two 8B models received the basic prompt; 20 random splits (seeds 0–19) checked dependence on the split. The remaining tables and figures are in Online Resource 1.')

# ---------------- 3 Results ----------------
h1(d, '3 Results')
h2(d, '3.1 Sample characteristics')
para(d, 'The analytic sample comprised 4,963 respondents for hypertension, 5,005 for diabetes and 4,440 for depression. Weighted mean age was about 49 years, 51% were female, and 62–65% were non-Hispanic White. Current smoking was 14.8–15.0% by weight. Weighted prevalence was 49.1% for hypertension, 13.2% for diabetes and 12.1% for depression; the corresponding unweighted prevalences were 55.0%, 16.2% and 12.5% (Table 1). The test sets contained 165, 49 and 38 positive respondents, respectively.')

h2(d, '3.2 Discrimination on the full analytic samples')
h_fs_q = [fsr(o, 'Qwen4-35B') for o in O3]
h_fs_l = [fsr(o, 'Logistic') for o in O3]
para(d, 'Table 2 and Fig. 1b give the primary comparison. On the full analytic samples, Qwen4 reached AUC 0.737 (95% CI 0.723–0.750) for hypertension, 0.737 (0.719–0.755) for diabetes and 0.657 (0.633–0.682) for depression, and Muse 0.699 (0.684–0.713), 0.690 (0.669–0.712) and 0.637 (0.611–0.663), against 0.767 (0.755–0.780), 0.792 (0.776–0.807) and 0.701 (0.679–0.724) for logistic regression; the other trained models reached 0.749–0.761, 0.781–0.791 and 0.663–0.698. Qwen4 was below logistic regression for every outcome (differences 0.030, 0.055 and 0.044; DeLong p < 0.001 for each). Survey-weighted AUC gave the same ordering (0.747, 0.764 and 0.639 for Qwen4 against 0.780, 0.812 and 0.681 for logistic regression), with paired differences of −0.034 (95% CI −0.044 to −0.023), −0.048 (−0.063 to −0.032) and −0.042 (−0.064 to −0.020) from balanced repeated replication. Muse was below logistic regression (DeLong p < 0.001 for each outcome); its survey-weighted AUC was 0.715, 0.699 and 0.631, and the paired weighted differences were −0.065 (−0.080 to −0.050), −0.113 (−0.131 to −0.094) and −0.051 (−0.103 to 0.001).')
para(d, 'Qwen4 answered positive for 61.4%, 25.8% and 16.7% of the full samples against observed prevalences of 55.0%, 16.2% and 12.5%, and Muse for 69.5%, 36.9% and 22.6%; their Brier scores were 0.263, 0.206 and 0.173 (Qwen4) and 0.300, 0.311 and 0.239 (Muse) against 0.193, 0.117 and 0.104 for logistic regression. Balanced accuracy at the binary answer was 0.681, 0.639 and 0.595 for Qwen4 and 0.702, 0.552 and 0.505 for logistic regression; the trained models answered positive for 60.6%, 4.0% and 0.3% of respondents.')

h2(d, '3.3 Test-set evaluation and prompt sensitivity')
para(d, 'On the 300-person test sets (Table 3, Fig. 1a), Qwen4 with the basic prompt reached AUC 0.748, 0.771 and 0.664, and Muse reached 0.668, 0.747 and 0.676. The AUC difference from logistic regression was 0.024 (95% CI −0.011 to 0.059; p = 0.160) for hypertension and 0.028 (−0.025 to 0.081; p = 0.299) for diabetes, both including zero, and 0.085 (0.029–0.146; p = 0.006) for depression. Qwen4 exceeded Muse for hypertension (0.079, 0.023–0.134; p = 0.003); the differences were 0.024 (−0.046 to 0.093) for diabetes and −0.012 (−0.088 to 0.065) for depression. This reflects power rather than a different pattern (Section 3.2).')
para(d, 'Prompt wording changed predicted positive rates far more than AUC (Fig. 2, Table S1). AUC for hypertension was 0.748 with the basic prompt, 0.749 with the definition and 0.754 with the few-shot prompt; for diabetes 0.771, 0.779 and 0.735; for depression 0.664, 0.700 and 0.741. The definition prompt raised the predicted positive rate to 86.0% for hypertension and 50.3% for depression, against observed 55.0% and 12.7%. No prompt format brought Qwen4 above logistic regression on all three outcomes.')

h2(d, '3.4 External validation in NHANES 2017–2018')
para(d, 'The 2017–2018 test sets contained 168, 57 and 26 positive respondents (Table 2, Fig. 1c). Logistic regression reached AUC 0.801, 0.740 and 0.712, and the other trained models 0.663–0.792. Qwen4 reached 0.750 (95% CI 0.693–0.804), 0.653 (0.578–0.726) and 0.646 (0.527–0.763); DeLong p against logistic regression was 0.004, <0.001 and 0.159. It classified 61.3%, 28.0% and 20.3% positive against observed 56.0%, 19.0% and 8.7%, with Brier scores 0.270, 0.267 and 0.176. Muse-30B reached 0.656 (0.594–0.720), 0.660 (0.578–0.741) and 0.525 (0.398–0.656); DeLong p against logistic regression was <0.001, 0.017 and 0.004, and against Qwen4 <0.001, 0.804 and 0.035. In the 2017–2018 hypertension test set, 3 respondents with normal blood pressure reported a previous diagnosis (BPQ020 = 1) but had missing BPQ050A; excluding them changed AUC by 0.003 (logistic), 0.004 (Qwen4) and 0.001 (Muse).')

h2(d, '3.5 Calibration of the Qwen4 scores')
para(d, 'Qwen4 over-predicted positive cases for all three outcomes (Fig. 3, Table 3; Online Resource 1, Figure S1). Mean predicted probability was 0.615, 0.255 and 0.217 against observed 0.550, 0.163 and 0.127; Brier scores were 0.261, 0.175 and 0.198, against 0.192, 0.114 and 0.101 for logistic regression. The calibration slope of the raw Qwen4 scores was 0.197, 0.260 and 0.149, against 0.984, 1.015 and 1.230 for logistic regression, and calibration-in-the-large was −1.047, −1.608 and −2.039 (Table S12). Platt scaling fitted on the separate 300-person calibration sample lowered Brier scores to 0.207, 0.118 and 0.107 and moved mean predicted probabilities to 0.561, 0.158 and 0.133, with calibration slopes of 1.035, 1.214 and 1.003; AUC was unchanged (0.748, 0.771 and 0.664).')
para(d, 'Two checks extended calibration beyond the test set. In the full analytic samples the raw Qwen4 scores had calibration slopes of 0.188, 0.198 and 0.144 and calibration-in-the-large of 0.000, −1.250 and −1.523, with Brier scores of 0.263, 0.206 and 0.173; five-fold cross-fitted Platt scaling reduced the Brier scores to 0.204, 0.124 and 0.106 (Table S25). Applying the 2021–2023 calibration parameters unchanged to the 2017–2018 external samples lowered the Brier score from 0.270 to 0.202 for hypertension, from 0.267 to 0.154 for diabetes and from 0.176 to 0.080 for depression, and raised the calibration slopes from 0.186, 0.119 and 0.144 to 0.909, 0.491 and 0.816 (Table S26).')
para(d, 'Decision curves are in Online Resource 1 (Figure S2, Table S15).')

h2(d, '3.6 How many labelled respondents does zero-shot Qwen4 replace?')
para(d, 'Fig. 4 shows the learning curve on the 300-person test sets. Logistic regression reached AUC 0.758, 0.772 and 0.693 with 300 labelled respondents, 0.764, 0.787 and 0.711 with 500, and 0.772, 0.799 and 0.749 with the full training set, against 0.748, 0.771 and 0.664 for zero-shot Qwen4. With about 300 labelled respondents a logistic model matched or exceeded the zero-shot LLM for all three outcomes: the two were within 0.01 AUC for hypertension (0.758 against 0.748) and diabetes (0.772 against 0.771), and logistic regression was 0.03 higher for depression (0.693 against 0.664). At 100 labels logistic regression was below Qwen4 for hypertension (0.722) and depression (0.643) and close for diabetes (0.749).')

h2(d, '3.7 Sensitivity and subgroup analyses')
para(d, 'When HbA1c was added to the diabetes predictors (292 test respondents with HbA1c), AUC rose from 0.772 to 0.941 for Qwen4, from 0.746 to 0.813 for Muse and from 0.799 to 0.952 for logistic regression, ordering unchanged; a positive control for outcome leakage (Table S8). Across three random few-shot example sets, mean AUC was 0.738 (SD 0.015), 0.764 (0.026) and 0.702 (0.039), and 77.7%, 78.3% and 58.0% of respondents gave the same answer under all three example sets (Table S9). The 8B models and 20 random splits are in Tables S10 and S17. Excluding the 181 respondents left 4,824 (812 events), with the four trained models refitted; AUC was 0.738 for Qwen4 and 0.793 for logistic regression (survey-weighted 0.766 and 0.812; paired weighted difference −0.046, 95% CI −0.062 to −0.031); on the 292 remaining test respondents logistic regression reached 0.800 and Qwen4 0.772 (DeLong p = 0.285). Model ordering was unchanged (Tables S27 and S28).')
para(d, 'Subgroup analyses are descriptive and given in Online Resource 1 (Figure S3 and S4, Table S13). Sex differences in balanced accuracy were small (0.544–0.728). By education, balanced accuracy ranged from 0.541 to 0.715 for Qwen4 and from 0.614 to 0.729 for Muse, with no consistent gradient.')

# ---------------- 4 Discussion ----------------
h1(d, '4 Discussion')
para(d, 'In three NHANES outcomes, two open-weight LLMs answering zero-shot did not match trained models on the same eight variables on the test sets and in an external cycle; on the full samples both were below logistic regression, Qwen4 by 0.03–0.06 AUC and Muse by 0.05–0.11, with survey-weighted AUC giving the same ordering. On the test sets Qwen4 differed from logistic regression only for depression, and Muse only for hypertension, showing how little 300 respondents separate models whose full-sample difference is 0.03. External validation reproduced the ordering for hypertension and diabetes, and Muse-30B was below logistic regression for all three.')
para(d, 'These results agree with the largest recent comparison: in a multi-site electronic health record study, locally trained models outperformed LLMs on clinical prediction [6]. One 2026 study in this journal reported the opposite: across 21,049 surgical records, a model with few-shot examples and model-generated features classified ASA physical status with 66% accuracy against 54% for LightGBM [18]. It used a different label, a surgical database and few-shot prompting, so it does not test the same question. The claim that zero-shot LLMs can exceed a trained baseline came from small training sets with many features [1]; ours had 4,000–4,700 respondents and eight features.')
para(d, 'The LLM scores were not usable as probabilities without recalibration. Calibration slopes of 0.15–0.26 mean the scores were over-confident; mean predicted probabilities were 0.615, 0.255 and 0.217 against observed 0.550, 0.163 and 0.127. Platt scaling on a separate 300-person calibration sample corrected the level and slope (1.00–1.21) and lowered Brier scores by 0.05–0.09, with AUC unchanged. Decision curves show what this buys: raw Qwen4 fell below the treat-none line at most thresholds for diabetes and depression, the recalibrated score sat in the logistic decision range for hypertension and diabetes, not depression. A calibration sample of a few hundred labelled respondents is therefore a prerequisite for using LLM scores as risks [8].')
para(d, 'Prompt wording was a second source of instability. The definition prompt raised the predicted positive rate for hypertension from 64.0% to 86.0% and for depression from 20.3% to 50.3% while AUC changed by 0.001 and 0.036. Few-shot examples moved positive rates by up to 32 percentage points, and for depression 42.0% of respondents received a different answer under the three example sets. Reporting the prompt text and the predicted positive rate alongside AUC is the minimum for this literature [7].')
para(d, 'The learning curve shows how much labelled data the LLM replaces. With about 300 labelled respondents, logistic regression on the same features matched zero-shot Qwen4 for hypertension and diabetes and was 0.03 higher for depression. At 100 labels the LLM was competitive for hypertension and depression. A user with a few hundred labelled outcomes and a short feature list has little reason to prefer the LLM; a user with fewer than about 100 labels might, if the scores are recalibrated.')
para(d, 'Prompt, calibration and threshold analyses rest on one 300-person test set per outcome; the full-sample comparison avoids that, and five-fold cross-fitted calibration reproduced the low slopes (0.19, 0.20, 0.14), but the parameters applied to the external sample came from 300 respondents per outcome. Only two large open-weight LLMs, two 8B models and zero-shot prompting were examined; fine-tuning, retrieval and larger proprietary models may differ. The eight features were chosen to be renderable as short text and to avoid outcome components; richer profiles were not tested. The HbA1c analysis was restricted to 292 test respondents and not repeated in 2017–2018; the 8B models received the basic prompt only. Muse full-sample answers came from a second run on a rented GPU; on the 300 overlapping respondents they agreed with the laptop answers used in Table 3 in 844 of 900 cases, and the repeat of the 900 test calls reproduced 93.7% of answers and moved AUC by 0.018, −0.071 and 0.005 (Table S29). The training-data cutoff of the two LLMs was not reported, so pre-training exposure to NHANES 2021–2023 cannot be excluded; it would favour the LLMs. DeLong tests and bootstrap intervals treat the test set as a simple random sample; weighted AUC in the test sets uses WTMEC2YR without design-based variance, and balanced repeated replication only for the full samples. NHANES is cross-sectional; no causal claim is made.')

# ---------------- 5 Conclusions ----------------
h1(d, '5 Conclusions')
para(d, 'Open-weight LLMs answering zero-shot ranked respondents slightly worse than logistic regression trained on the same eight survey variables on the test sets and in an external cycle, and both models did so in the full samples, where the Muse weighted difference for depression included zero; their raw probabilities were miscalibrated. Platt scaling on a few hundred labelled respondents corrected the Brier score and the calibration slope but not the ranking, and logistic regression on 300 labelled respondents matched the zero-shot LLM. For individual prediction from structured survey data, trained models remain the default; an LLM score needs a labelled calibration sample before it can be read as a probability.')

# ---------------- Declarations ----------------
h1(d, 'Statements and Declarations')
para(d, 'Ethics approval. The NHANES protocols were approved by the National Center for Health Statistics Research Ethics Review Board, and all participants provided written informed consent. This secondary analysis used publicly available, de-identified data; additional institutional review board approval was not required. Under Article 32 of the Measures for Ethical Review of Life Science and Medical Research Involving Human Subjects (2023), retrospective studies using de-identified secondary data are exempt from additional ethical review.', indent=False)
para(d, 'Consent to participate. Not applicable; public, de-identified data.', indent=False)
para(d, 'Consent to publish. Not applicable.', indent=False)
para(d, 'Data availability. NHANES 2021–2023 and 2017–2018 data are available from the National Center for Health Statistics (https://wwwn.cdc.gov/nchs/nhanes/). Analysis code, derived analytic datasets, test sets, per-respondent model outputs and derived tables are in the same public repository (https://github.com/sanweisg/nhanes-llm-zeroshot-benchmark) and available from the corresponding author.', indent=False)
para(d, 'Code availability. Python 3.12 (pandas 2.3, scikit-learn 1.9, XGBoost 3.4, LightGBM 4.7); R 4.6.1 (ggplot2 4.0.3). Analysis scripts and prompt templates are available at the same repository and from the corresponding author on reasonable request.', indent=False)
para(d, 'Protocol and registration. No separate protocol; the study was not registered.', indent=False)
para(d, 'Funding. No specific grant from any funding agency in the public, commercial or not-for-profit sectors.', indent=False)
para(d, 'Acknowledgements. Not applicable.', indent=False)
para(d, 'Competing interests. The author declares no competing interests.', indent=False)
para(d, 'Author contributions. Jinlu Yan is the sole author and corresponding author; he specified the research question, supervised the analysis, reviewed all results and wrote the manuscript.', indent=False)
para(d, 'AI disclosure. DeepSeek (DeepSeek Harness desktop client, December 2025 to December 2026) was used to design the analysis, write analysis and figure code, and draft and edit the manuscript; representative prompts asked for code to fit and evaluate the models, rewriting of Methods and Discussion paragraphs, and checking of numbers against result files. Other large language models checked the manuscript and code for errors. The author verified all outputs, numbers, citations and references and takes full responsibility for the content.', indent=False)

# ---------------- References ----------------
h1(d, 'References')
refs = [
 'Grushina D, Kuvshinova K, Kostromina A, Temirkhanov A, Mitrovic M, Simakov D (2026) Do you even need more data? Rethinking LLM deployment for label-scarce tabular classification with TabLens. arXiv:2605.24417. https://doi.org/10.48550/arXiv.2605.24417',
 'Jiang LY, Liu XC, Nejatian NP, et al (2023) Health system-scale language models are all-purpose prediction engines. Nature 619:357–362. https://doi.org/10.1038/s41586-023-06160-y',
 'Hager P, Jungmann F, Holland R, et al (2024) Evaluation and mitigation of the limitations of large language models in clinical decision-making. Nat Med 30:2613–2622. https://doi.org/10.1038/s41591-024-03097-1',
 'Wornow M, Xu Y, Thapa R, et al (2023) The shaky foundations of large language models and foundation models for electronic health records. npj Digit Med 6:135. https://doi.org/10.1038/s41746-023-00879-8',
 'Ghaffarzadeh-Esfahani M, Ghaffarzadeh-Esfahani M, Salahi-Niri A, et al (2025) Large language models versus classical machine learning performance in COVID-19 mortality prediction using high-dimensional tabular data. Sci Rep 15:42712. https://doi.org/10.1038/s41598-025-26705-7',
 'Brown KE, Yan C, Li Z, et al (2025) Large language models are less effective at clinical prediction tasks than locally trained machine learning models. J Am Med Inform Assoc 32(5):811–822. https://doi.org/10.1093/jamia/ocaf038',
 'Kuo JR, Chen GY, Yap XHV, et al (2026) Prompt-sensitive decision behavior of large language models in intensive care unit mortality prediction for spontaneous intracerebral hemorrhage: comparative benchmarking study. J Med Internet Res 28:e29701. https://doi.org/10.2196/29701',
 'Collins GS, Moons KGM, Dhiman P, et al (2024) TRIPOD+AI statement: updated guidance for reporting clinical prediction models that use regression or machine learning methods. BMJ 385:e078378. https://doi.org/10.1136/bmj-2023-078378',
 'Gallifant J, Afshar M, Ameen S, et al (2025) The TRIPOD-LLM reporting guideline for studies using large language models. Nat Med 31:60–69. https://doi.org/10.1038/s41591-024-03425-5',
 'National Center for Health Statistics (2025) National Health and Nutrition Examination Survey, 2021–2023. https://wwwn.cdc.gov/nchs/nhanes/. Accessed 31 December 2026',
 'Lundberg SM, Lee SI (2017) A unified approach to interpreting model predictions. Adv Neural Inf Process Syst 30:4765–4774. https://doi.org/10.48550/arXiv.1705.07874',
 'Lundberg SM, Erion G, Chen H, et al (2020) From local explanations to global understanding with explainable AI for trees. Nat Mach Intell 2:56–67. https://doi.org/10.1038/s42256-019-0138-9',
 'Kim S, Park S, Ryu Y (2026) Survey-weighted explainable gradient boosting for regional disparities in PHQ-9-defined depression in Korea: 2024 Korea Community Health Survey. Asian Nurs Res 20(5):493–503. https://doi.org/10.1016/j.anr.2026.10.004',
 'He Y, Ge H (2026) Service-access factors add predictive information for lifetime HIV testing among United States adults: a survey-weighted explainable machine-learning study. Front Public Health 14:1954519. https://doi.org/10.3389/fpubh.2026.1954519',
 'Li S, He J, Li F, Jin C, Tian H (2026) Who is more likely to receive up-to-date lung cancer screening? Identifying key barriers using principal component analysis and SHAP modeling: a weighted cross-sectional analysis of the 2024 BRFSS. Front Public Health 14:1803742. https://doi.org/10.3389/fpubh.2026.1803742',
 'MacNell N, Feinstein L, Wilkerson J, et al (2023) Implementing machine learning methods with complex survey data: lessons learned on the impacts of accounting sampling weights in gradient boosting. PLoS ONE 18(1):e0280387. https://doi.org/10.1371/journal.pone.0280387',
 'Dagdoug M, Haziza D (2026) Machine learning methods for finite-population parameter estimation in survey sampling. Annu Rev Stat Appl. https://doi.org/10.1146/annurev-statistics-042925-080439',
 'Ko SY, Huang TY, Huang MS, et al (2026) Comparative analysis of large language models and machine learning for ASA classification using structured electronic health record data. J Med Syst 50:66. https://doi.org/10.1007/s10916-026-02393-2',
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
table(d, T1, 'Table 1. Weighted characteristics of the NHANES 2021–2023 analytic samples.', 'Note. Weighted means or percentages (WTMEC2YR); respondents with missing values on the eight features or the outcome were excluded.', fs_=8.4)

# ---- Table 2: full sample and external ----
rows = []
for o in O3:
    for setting in ['Full sample', 'External 2017–2018']:
        for label in ['Logistic regression', 'Qwen4-35B', 'Muse-30B']:
            if setting == 'Full sample':
                if label == 'Logistic regression':
                    r = fsr(o, 'Logistic'); auc_s = f"{r.auc:.3f} ({r.auc_lo:.3f}–{r.auc_hi:.3f})"; d_s = 'Reference'; p_s = '—'
                    w_s = f"{r.auc_w:.3f} ({r.auc_w_lo:.3f}–{r.auc_w_hi:.3f})"
                elif label == 'Qwen4-35B':
                    r = fsr(o, 'Qwen4-35B'); auc_s = f"{r.auc:.3f} ({r.auc_lo:.3f}–{r.auc_hi:.3f})"
                    b = brrd[brrd.outcome == o].iloc[0]; d_s = (f"{b['diff']:.3f} ({b.lo:.3f} to {b.hi:.3f})").replace('-', '−')
                    p_s = pv(fsd[(fsd.outcome == o) & (fsd.comparison == 'Logistic vs Qwen4-35B')].iloc[0].p)
                    w_s = f"{r.auc_w:.3f} ({r.auc_w_lo:.3f}–{r.auc_w_hi:.3f})"
                else:
                    r = fsm[fsm.outcome == o].iloc[0]; auc_s = f"{r.auc:.3f} ({r.auc_lo:.3f}–{r.auc_hi:.3f})"
                    b = brrm[brrm.outcome == o].iloc[0]; d_s = (f"{b['diff']:.3f} ({b.lo:.3f} to {b.hi:.3f})").replace('-', '−')
                    p_s = pv(fsmd[(fsmd.outcome == o) & (fsmd.comparison == 'Logistic vs Muse-30B')].iloc[0].p)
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
table(d, T3, 'Table 2. Discrimination in the full analytic samples and in the external NHANES 2017–2018 sample.', 'Note. Full sample: Qwen4-35B and Muse-30B answered the basic prompt; trained models are five-fold out-of-fold predictions; weighted AUC differences and CIs come from balanced repeated replication (64 replicates, Fay 0.5). External: models were applied unchanged and weighted AUC was not estimated; the external test sets contained 168, 57 and 26 positive respondents. Muse-30B full-sample answers came from a separate run on a different GPU (Section 2.3); for depression the weighted difference included zero.', fs_=7.2)

# ---- Table 3: test set ----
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
table(d, T2, 'Table 3. Discrimination and calibration on the 300-person test sets.', 'Note. AUC and Brier score use the continuous score; the AUC difference is logistic minus the model (positive means the LLM is lower), and DeLong p compares the model with logistic regression. Calibration slope is from regressing the outcome on the logit of the predicted probability (ideal 1). After Platt scaling the Brier score was 0.207, 0.118 and 0.107, the slope 1.035, 1.214 and 1.003, and AUC was unchanged (Table S2). For Muse-30B the calibration slope was 0.060, 0.071 and 0.057 (Table S18); its token probabilities were almost binary.', fs_=7.4)

# ---------------- Figures ----------------
d.add_page_break()
h1(d, 'Figures')
figure(d, os.path.join(FIG, "Figure1_auc_settings_preview.png"),
       'Fig. 1. AUC (95% CI) in the three settings: (a) 300-person test sets; (b) full analytic samples; (c) external NHANES 2017–2018 sample. Points are logistic regression, Qwen4-35B and Muse-30B. Muse-30B full-sample answers came from a separate GPU run.', 15.8)
figure(d, os.path.join(FIG, "Figure3_prompt_sensitivity_preview.png"),
       'Fig. 2. Prompt sensitivity of Qwen4-35B: (a) AUC and (b) proportion classified positive under the basic, definition and few-shot prompts; dashed lines are observed prevalence; bars are 95% CIs.', 15.0)
figure(d, os.path.join(FIG, "Figure2_calibration_preview.png"),
       'Fig. 3. Calibration on the 300-person test sets: points are quintiles of predicted probability, the diagonal is perfect calibration, and the lines are logistic regression, Qwen4-35B raw scores and Qwen4-35B after Platt scaling fitted on a separate 300-person calibration sample.', 15.8)
figure(d, os.path.join(FIG, "Figure4_learning_curve_preview.png"),
       'Fig. 4. Learning curve on the 300-person test sets; points are mean AUC of logistic regression over 20 draws of n labelled respondents, bars are ±1 SD, the solid line is logistic regression trained on the full training set, and the dashed line is zero-shot Qwen4-35B.', 15.8)

add_page_numbers(d)
d.save(OUT)
print("v4 manuscript saved", OUT)
