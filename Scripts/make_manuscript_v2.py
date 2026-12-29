# -*- coding: utf-8 -*-
import os, shutil
import pandas as pd, numpy as np
from docx import Document
from docx.shared import Pt, Cm
from docx.enum.text import WD_ALIGN_PARAGRAPH, WD_LINE_SPACING
from docx.enum.table import WD_TABLE_ALIGNMENT
from docx.oxml.ns import qn
from docx.oxml import OxmlElement

BASE = r"C:\Users\Administrator\Documents\deepseek-harness\default-workspace\nhanes_fairness"
PKG = r"C:\Users\Administrator\Desktop\LLM_NHANES_投稿包"
for sub in ["Figures", "Scripts", "Tables", "Data"]:
    os.makedirs(os.path.join(PKG, sub), exist_ok=True)

s = pd.read_csv(os.path.join(BASE, "v2_main_summary.csv"))
ci = pd.read_csv(os.path.join(BASE, "v2_auc_ci.csv"))
cal = pd.read_csv(os.path.join(BASE, "v2_calibration.csv"))
t1 = pd.read_csv(os.path.join(BASE, "table1_characteristics_v2.csv"))
sg = pd.read_csv(os.path.join(BASE, "v2_subgroups.csv"))
yd = pd.read_csv(os.path.join(BASE, "v2_youden.csv"))

outlab = {"HTN": "Hypertension", "DIAB": "Diabetes", "DEPR": "Depression"}
for o in ["HTN", "DIAB", "DEPR"]:
    s.loc[s.outcome == o, "true_rate"] = pd.read_csv(os.path.join(BASE, f"test300_v2_{o}.csv"))[o].mean()

def fmt(x, n=3):
    if pd.isna(x): return "NA"
    return f"{x:.{n}f}"

# ---------------- docx helpers ----------------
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
    tcPr = cell._tc.get_or_add_tcPr(); b = tcPr.find(qn('w:tcBorders'))
    if b is None: b = OxmlElement('w:tcBorders'); tcPr.append(b)
    for edge, sz in (('top', top), ('bottom', bottom)):
        if sz is not None:
            el = OxmlElement('w:' + edge); el.set(qn('w:val'), 'single'); el.set(qn('w:sz'), str(sz))
            el.set(qn('w:space'), '0'); el.set(qn('w:color'), '000000'); b.append(el)

def table(d, df, caption, note=None, fs=8.0, first_left=True):
    cp = d.add_paragraph(); cp.paragraph_format.space_before = Pt(8); cp.paragraph_format.space_after = Pt(3)
    set_run(cp.add_run(caption), 9.5, True)
    t = d.add_table(rows=len(df) + 1, cols=len(df.columns)); t.alignment = WD_TABLE_ALIGNMENT.CENTER
    for j, c in enumerate(df.columns):
        cell = t.cell(0, j); cell.text = ''; p = cell.paragraphs[0]; p.alignment = WD_ALIGN_PARAGRAPH.CENTER
        set_run(p.add_run(str(c)), fs, True)
    for i, (_, row) in enumerate(df.iterrows()):
        for j, v in enumerate(row):
            cell = t.cell(i + 1, j); cell.text = ''; p = cell.paragraphs[0]
            p.alignment = WD_ALIGN_PARAGRAPH.LEFT if (j == 0 and first_left) else WD_ALIGN_PARAGRAPH.CENTER
            set_run(p.add_run(str(v)), fs)
    for j in range(len(df.columns)):
        borders(t.cell(0, j), top=12, bottom=6); borders(t.cell(len(df), j), bottom=12)
    if note:
        np_ = d.add_paragraph(); np_.paragraph_format.space_before = Pt(2)
        set_run(np_.add_run(note), 8.0, italic=True)

def figure(d, path, caption, w=15.5):
    p = d.add_paragraph(); p.alignment = WD_ALIGN_PARAGRAPH.CENTER
    p.add_run().add_picture(path, width=Cm(w))
    cp = d.add_paragraph(); cp.paragraph_format.space_after = Pt(8); set_run(cp.add_run(caption), 9.0)

# ---------------- table data ----------------
T1 = pd.DataFrame([
 ['Age, years', fmt(t1.age.iloc[0], 1), fmt(t1.age.iloc[1], 1), fmt(t1.age.iloc[2], 1)],
 ['Female, %', fmt(t1.female.iloc[0], 1), fmt(t1.female.iloc[1], 1), fmt(t1.female.iloc[2], 1)],
 ['Non-Hispanic White, %', fmt(t1.nhw.iloc[0], 1), fmt(t1.nhw.iloc[1], 1), fmt(t1.nhw.iloc[2], 1)],
 ['Non-Hispanic Black, %', fmt(t1.nhb.iloc[0], 1), fmt(t1.nhb.iloc[1], 1), fmt(t1.nhb.iloc[2], 1)],
 ['Mexican American, %', fmt(t1.mexam.iloc[0], 1), fmt(t1.mexam.iloc[1], 1), fmt(t1.mexam.iloc[2], 1)],
 ['Other race/ethnicity, %', fmt(t1.other.iloc[0], 1), fmt(t1.other.iloc[1], 1), fmt(t1.other.iloc[2], 1)],
 ['Some college or above, %', fmt(t1.college.iloc[0], 1), fmt(t1.college.iloc[1], 1), fmt(t1.college.iloc[2], 1)],
 ['Income-to-poverty ratio', fmt(t1.pir.iloc[0], 1), fmt(t1.pir.iloc[1], 1), fmt(t1.pir.iloc[2], 1)],
 ['Body mass index, kg/m²', fmt(t1.bmi.iloc[0], 1), fmt(t1.bmi.iloc[1], 1), fmt(t1.bmi.iloc[2], 1)],
 ['Waist circumference, cm', fmt(t1.waist.iloc[0], 1), fmt(t1.waist.iloc[1], 1), fmt(t1.waist.iloc[2], 1)],
 ['Current smoking, %', fmt(t1.smoke.iloc[0], 1), fmt(t1.smoke.iloc[1], 1), fmt(t1.smoke.iloc[2], 1)],
 ['Weighted prevalence, %', fmt(t1.prev_w.iloc[0], 1), fmt(t1.prev_w.iloc[1], 1), fmt(t1.prev_w.iloc[2], 1)],
 ['Unweighted prevalence, %', fmt(t1.prev_unw.iloc[0], 1), fmt(t1.prev_unw.iloc[1], 1), fmt(t1.prev_unw.iloc[2], 1)],
 ['Analytic sample, n', f"{int(t1.n.iloc[0]):,}", f"{int(t1.n.iloc[1]):,}", f"{int(t1.n.iloc[2]):,}"],
], columns=['Characteristic', 'Hypertension', 'Diabetes', 'Depression'])

order = ["Qwen4-35B (basic)", "Muse-30B (reasoning)", "Logistic", "Random forest", "XGBoost", "LightGBM"]
rows = []
for o in ["HTN", "DIAB", "DEPR"]:
    for m in order:
        r = s[(s.outcome == o) & (s.model == m)].iloc[0]
        rows.append([outlab[o], m, fmt(r.acc), fmt(r.bacc), fmt(r.sens), fmt(r.spec), fmt(r.mcc), fmt(r.auc), fmt(r.auc_w), fmt(r.brier), fmt(r.yes_rate * 100, 1)])
T2 = pd.DataFrame(rows, columns=['Outcome', 'Model', 'Accuracy', 'Balanced accuracy', 'Sensitivity', 'Specificity', 'MCC', 'AUC', 'Weighted AUC', 'Brier', 'Positive (%)'])

rows = []
for o in ["HTN", "DIAB", "DEPR"]:
    for pr, lab in [("basic", "Basic"), ("criteria", "With definition"), ("fewshot", "Few-shot")]:
        r = s[(s.outcome == o) & (s.model == f"Qwen4-35B ({pr})")].iloc[0]
        rows.append([outlab[o], lab, fmt(r.auc), fmt(r.auc_w), fmt(r.brier), fmt(r.acc), fmt(r.bacc), fmt(r.sens), fmt(r.spec), fmt(r.yes_rate * 100, 1)])
T3 = pd.DataFrame(rows, columns=['Outcome', 'Prompt', 'AUC', 'Weighted AUC', 'Brier', 'Accuracy', 'Balanced accuracy', 'Sensitivity', 'Specificity', 'Positive (%)'])

rows = []
for _, r in ci.iterrows():
    def ci2(lo, hi):
        return (f"{lo:.3f} to {hi:.3f}").replace("-", "\u2212")
    rows.append([outlab[r.outcome], f"{r.logistic:.3f} ({ci2(r.logistic_lo, r.logistic_hi)})",
                 f"{r.qwen:.3f} ({ci2(r.qwen_lo, r.qwen_hi)})", f"{r.muse:.3f} ({ci2(r.muse_lo, r.muse_hi)})",
                 f"{r.log_minus_qwen:.3f} ({ci2(r.lq_lo, r.lq_hi)})", f"{r.log_minus_muse:.3f} ({ci2(r.lm_lo, r.lm_hi)})",
                 f"{r.qwen_minus_muse:.3f} ({ci2(r.qm_lo, r.qm_hi)})"])
T4 = pd.DataFrame(rows, columns=['Outcome', 'Logistic AUC (95% CI)', 'Qwen4 AUC (95% CI)', 'Muse AUC (95% CI)', 'Logistic − Qwen4', 'Logistic − Muse', 'Qwen4 − Muse'])

rows = []
for _, r in cal.iterrows():
    rows.append([outlab[r.outcome], fmt(r.raw_brier), fmt(r.platt_brier), fmt(r.raw_auc), fmt(r.platt_auc),
                 fmt(r.mean_p_raw), fmt(r.mean_p_platt), fmt(r.true)])
T5 = pd.DataFrame(rows, columns=['Outcome', 'Brier, raw', 'Brier, Platt', 'AUC, raw', 'AUC, Platt', 'Mean p, raw', 'Mean p, Platt', 'Observed'])

a = sg[sg.group == "ageg"].copy()
a["age"] = a.level.replace({"(17, 40]": "20–40", "(40, 60]": "41–60", "(60, 80]": "61–80"})
rows = []
for o in ["HTN", "DIAB", "DEPR"]:
    for age in ["20–40", "41–60", "61–80"]:
        q_ = a[(a.outcome == o) & (a.age == age) & (a.model == "qwen")].iloc[0]
        m_ = a[(a.outcome == o) & (a.age == age) & (a.model == "muse")].iloc[0]
        rows.append([outlab[o], age, str(int(q_.n)), fmt(q_.true_rate * 100, 1), fmt(q_.pred_rate * 100, 1), fmt(m_.pred_rate * 100, 1), fmt(q_.bacc), fmt(m_.bacc)])
T6 = pd.DataFrame(rows, columns=['Outcome', 'Age, years', 'n', 'Observed positive (%)', 'Qwen4 positive (%)', 'Muse positive (%)', 'Qwen4 balanced accuracy', 'Muse balanced accuracy'])

# ---------------- English manuscript ----------------
d = new_doc()
p = d.add_paragraph(); p.alignment = WD_ALIGN_PARAGRAPH.CENTER
set_run(p.add_run('Zero-Shot Prediction of Cardiometabolic and Mental Health Outcomes from National Survey Profiles by Open-Source Large Language Models: A Benchmark Against Traditional Machine Learning on NHANES 2021–2023'), 15, True)
p = d.add_paragraph(); p.alignment = WD_ALIGN_PARAGRAPH.CENTER; set_run(p.add_run('Jinlu Yan'), 11, True)
p = d.add_paragraph(); p.alignment = WD_ALIGN_PARAGRAPH.CENTER; set_run(p.add_run('ORCID: 0009-0002-5072-3509'), 10.5)
p = d.add_paragraph(); p.alignment = WD_ALIGN_PARAGRAPH.CENTER; set_run(p.add_run('School of Public Health, North China University of Science and Technology, Tangshan, Hebei, China'), 10.5)
p = d.add_paragraph(); p.alignment = WD_ALIGN_PARAGRAPH.CENTER; set_run(p.add_run('Corresponding author: Jinlu Yan, jinlu@stu.ncst.edu.cn'), 10.5)
p = d.add_paragraph(); p.alignment = WD_ALIGN_PARAGRAPH.CENTER; set_run(p.add_run('Original Research; Tables: 6; Figures: 7'), 9.5, italic=True)
d.add_page_break()

h1(d, 'Abstract')
para(d, 'Background: Large language models (LLMs) can read a row of survey data serialised as text and return a prediction without task-specific training. How such predictions compare with trained models is less clear, particularly when both are scored as probability estimates and no outcome component is supplied as a predictor. We benchmarked two open-source LLMs, with two 8B models as sensitivity analyses, against four trained models for hypertension, diabetes and depression in NHANES 2021–2023.', 10.5)
para(d, 'Methods: We analysed adults aged 20 years or older. Eight features were used: age, sex, race/ethnicity, education, income-to-poverty ratio, body mass index, waist circumference and current smoking. HbA1c, blood pressure and PHQ-9 items were excluded from the predictors because each is part of an outcome definition. For each outcome, 300 respondents formed a stratified test set (random seed 42) and the remainder the training set. Logistic regression, random forest, XGBoost and LightGBM were trained. Qwen4-35B-A3B answered three zero-shot prompts (basic, with outcome definition, few-shot); Muse-Glimmer-1.5-30B answered the basic prompt with low reasoning effort. Continuous scores were derived from the log-probabilities of the Yes and No tokens; binary answers were also analysed. Calibration used Platt scaling fitted on a separate 300-person calibration sample drawn from the training set. AUC 95% confidence intervals (CIs) came from 2,000 bootstrap resamples, and AUC differences were tested with the DeLong test. Calibration slope and decision curves were also examined. Sensitivity analyses added HbA1c to the diabetes predictors, repeated the few-shot prompt with two further random example sets, and evaluated two 8B models (Qwen3-8B and Llama-3.1-8B-Instruct).', 10.5)
para(d, 'Results: Analytic samples were 4,963 (hypertension), 5,005 (diabetes) and 4,440 (depression). AUCs for logistic regression, Qwen4 (basic) and Muse were 0.772, 0.748 and 0.668 for hypertension; 0.799, 0.771 and 0.747 for diabetes; and 0.749, 0.664 and 0.676 for depression. The AUC difference from logistic regression was 0.024 (95% CI −0.011 to 0.059) for Qwen4 and 0.104 (0.053–0.156) for Muse in hypertension; 0.028 (−0.025 to 0.081) and 0.052 (−0.015 to 0.120) in diabetes; and 0.085 (0.029–0.146) and 0.073 (−0.018 to 0.168) in depression. Brier scores for Qwen4 were 0.261, 0.175 and 0.198, against 0.192, 0.114 and 0.101 for logistic regression. Independent Platt scaling reduced the Qwen4 Brier score to 0.207, 0.118 and 0.107 without changing AUC. Qwen4 classified 64.0%, 25.0% and 20.3% of respondents as positive, and Muse 71.0%, 38.7% and 28.7%, against observed prevalences of 55.0%, 16.3% and 12.7%. DeLong tests gave p = 0.160 (hypertension), 0.299 (diabetes) and 0.006 (depression) for Qwen4 versus logistic regression. The calibration slope of raw Qwen4 scores was 0.15–0.26; after Platt scaling it was 1.00–1.21. Adding HbA1c to the diabetes predictors raised the Qwen4 AUC from 0.772 to 0.941 on the 292 test respondents with HbA1c available. The two 8B models reached AUC 0.618–0.723, below both larger models. On the full analytic samples, Qwen4 reached AUC 0.737, 0.737 and 0.657 against 0.767, 0.792 and 0.701 for logistic regression (DeLong p < 0.001 for all three). In NHANES 2017–2018, Qwen4 reached AUC 0.750, 0.653 and 0.646 against 0.801, 0.740 and 0.712 for logistic regression.', 10.5)
para(d, 'Conclusions: With continuous token-probability scores and no outcome component among the predictors, Qwen4-35B was not distinguishable from logistic regression for hypertension and diabetes and had lower discrimination for depression on the 300-person test sets, but was slightly below logistic regression for all three outcomes on the full samples; Muse-30B was below logistic regression for all three outcomes. Both LLMs over-predicted positive cases, and independent Platt scaling corrected much of the Brier-score gap without changing discrimination. Zero-shot LLMs are a reasonable screening baseline for some survey outcomes but do not replace trained models.', 10.5)
p = d.add_paragraph(); set_run(p.add_run('Keywords: '), 10.5, True); set_run(p.add_run('large language models; zero-shot prediction; NHANES; tabular data; calibration; machine learning'), 10.5)

h1(d, '1 Introduction')
para(d, 'Large language models can take a row of tabular data serialised as text and return a prediction without task-specific training. That zero-shot ability has led researchers to propose LLMs as general-purpose predictors for clinical and survey data, including language models as estimators of real-world health data and LLM deployment for label-scarce tabular classification [1,2]. Reporting standards for prediction-model studies and for studies using LLMs are now available [11,12], and health-system LLMs have been evaluated on structured records [13–17]; earlier work also examined few-shot classification of tabular data with LLMs [18,19]. Whether an LLM prompted zero-shot, without task-specific training, can rank respondents as well as a model trained on the same survey is an empirical question with direct practical consequences.')
para(d, 'Health surveys such as the National Health and Nutrition Examination Survey (NHANES) provide a standard test case. They contain a compact set of demographic, anthropometric and laboratory variables, well-defined binary outcomes, and a complex sampling design. Machine-learning benchmarks on NHANES are abundant, and explainable models are widely reported [3–7]. A growing literature also cautions that machine-learning analyses of complex surveys must account for sampling weights and design variables [8,9]. Neither literature answers whether a general-purpose LLM can predict an individual survey outcome zero-shot, or how its errors differ from those of a trained model when both are scored on the same test set.')
para(d, 'We compared two open-source LLMs, Qwen4-35B-A3B and Muse-Glimmer-1.5-30B, with four trained models on three NHANES 2021–2023 outcomes: hypertension, diabetes and depression. The comparison covers discrimination, calibration, prompt sensitivity and subgroup behaviour. The aim is to measure where zero-shot LLM prediction succeeds or fails, not to propose a new predictor.')

h1(d, '2 Methods')
h2(d, '2.1 Data and outcomes')
para(d, 'We used the 2021–2023 cycle of NHANES [10] (files DEMO_L, BPXO_L, BMX_L, GHB_L, DIQ_L, DPQ_L, BPQ_L and SMQ_L), a stratified multistage probability sample of the US non-institutionalised population. We restricted the analysis to adults aged 20 years or older; education is recorded only from age 20 years, and the 273 respondents aged 18–19 years had no education value and were excluded. The examination weight WTMEC2YR was used for weighted estimates.')
para(d, 'Three binary outcomes were defined a priori. Hypertension was a mean systolic blood pressure of at least 130 mmHg or a mean diastolic blood pressure of at least 80 mmHg over the available oscillometric readings, or current antihypertensive medication (BPQ150 = 1). Diabetes was HbA1c of at least 6.5% or a self-reported diagnosis (DIQ010 = 1). Depression was a Patient Health Questionnaire-9 (PHQ-9) score of at least 10; the score was calculated only when all nine items were answered, and respondents with any missing item were treated as missing for this outcome. Missing values on BPQ150 (2021–2023) or BPQ050A (2017–2018) were coded as no antihypertensive use, missing HbA1c as no laboratory evidence of diabetes, and DIQ010 = 3 (borderline) as no self-reported diagnosis.')
para(d, 'The eight features were age, sex, race/ethnicity (five categories), education (five categories), income-to-poverty ratio, body mass index, waist circumference and current smoking. Current smoking was defined as smoking every day or some days (SMQ040 = 1 or 2) among respondents who had smoked at least 100 cigarettes in life (SMQ020 = 1); former and never smokers were coded as non-current. HbA1c was not used as a predictor because it is part of the diabetes definition; blood pressure, antihypertensive use and PHQ-9 items were likewise excluded, so no outcome component appears among the predictors. Respondents with missing values on the eight features or on the outcome were excluded from the analysis of that outcome (Table 1).')
h2(d, '2.2 Data split and traditional models')
para(d, 'For each outcome, the analytic sample was randomly split into a test set of 300 respondents and a training set containing the remainder, stratified by the outcome (random seed 42). This fixed-size test set was about 6% of each analytic sample. Four models were trained on the training set: logistic regression (continuous features standardised, categorical features one-hot encoded), random forest (300 trees, maximum depth 8, minimum leaf size 20), XGBoost (300 trees, maximum depth 4, learning rate 0.05, row and column subsampling 0.8) and LightGBM (same settings as XGBoost). An all-negative classifier and, for diabetes, two deterministic rules (HbA1c ≥ 6.5%; HbA1c ≥ 6.5% or self-reported diagnosis) were added as reference points.')
h2(d, '2.3 Large language models')
para(d, 'Both LLMs were run locally through llama.cpp (build b13435, context size 4096 tokens) on a single consumer GPU (NVIDIA GeForce RTX 4080 Laptop, 12 GB memory). Each call took about 0.9 s for Qwen4-35B-A3B and 27 s for Muse-Glimmer-1.5-30B; because both models ran locally, no API costs were incurred. Qwen4-35B-A3B (UD-IQ4_XS quantization) was queried with thinking disabled, temperature 0 and a maximum of 4 output tokens. Muse-Glimmer-1.5-30B (UD-Q3_K_XL quantization) was queried with reasoning effort set to low, temperature 0 and a maximum of 600 output tokens; one truncated response was re-run at 900 tokens. Answers wrapped in Markdown formatting were normalised before parsing. For Qwen4 a response was coded positive if its first word was “Yes” and negative if its first word was “No”; for Muse, whose answers include a short reasoning trace, the last “Yes” or “No” token was used. For Qwen4 the server returned the log-probabilities of the top 10 candidate tokens at the content token that carried the Yes or No answer, and for Muse the top 20 candidate tokens at the content token that was “Yes” or “No”; because 1,100 of the 2,700 test answers were wrapped in Markdown asterisks, the Yes/No probability for those answers was read in a repeat call with the identical prompt; for 68 of the 520 few-shot test answers the repeat call returned the opposite answer, and the repeat answer was used; in both cases the probability of “Yes” was computed as exp(log p_Yes) / [exp(log p_Yes) + exp(log p_No)] from the candidate tokens equal to Yes or No and used as the continuous score. Where a truncated response contained no answer, the call was repeated with a larger token limit; all 900 Muse responses ended with a Yes or No answer.')
para(d, 'Each respondent profile was rendered as eight lines of text. Qwen4 received three prompt formats. The basic prompt asked whether the person had the outcome and required a one-word Yes/No answer. The definition prompt added the outcome definition used in Section 2.1. The few-shot prompt included four labelled profiles drawn from the training set (two positive, two negative) before the target profile. Muse received the basic prompt only. The full prompt texts are in Appendix A.')
para(d, 'Two smaller open-weight models were added as sensitivity analyses: Qwen3-8B (Q4_K_M quantization, thinking disabled, temperature 0, maximum 8 output tokens) and Llama-3.1-8B-Instruct (Q4_K_M quantization, temperature 0, maximum 8 output tokens). Both received the basic prompt and were scored in the same way as the larger models; all 1,800 responses ended with a Yes or No answer. For the few-shot stability analysis, two further example sets were drawn from the training set with independent random seeds (101 and 202), each containing two positive and two negative profiles, and the whole test set was queried again (1,800 calls).')
h2(d, '2.4 Metrics and statistical analysis')
para(d, 'We report accuracy, balanced accuracy, sensitivity, specificity, Matthews correlation coefficient (MCC), AUC, survey-weighted AUC (using WTMEC2YR), Brier score and the proportion of respondents classified positive (the model’s own Yes/No answer for the LLMs; a predicted probability of at least 0.5 for the trained models). AUC and Brier score use the continuous token-probability score; accuracy and the other classification measures use the binary answer. AUC 95% confidence intervals (CIs) were obtained from 2,000 bootstrap resamples of the 300-person test set; differences in AUC between logistic regression and each LLM, and between the two LLMs, used the same resamples.')
para(d, 'Calibration of the Qwen4 basic-prompt scores was assessed with Platt scaling fitted on a separate calibration sample of 300 respondents drawn at random from the training set (stratified by outcome) and applied unchanged to the test set. The calibration sample was drawn from the training set and was therefore part of the data used to fit the trained models; it was disjoint from the test set and was used only to estimate the Platt parameters. Because Platt scaling is monotone, the AUC is unchanged by construction. To examine threshold choice, the Youden threshold was selected on the training set for the trained models and on the calibration sample for Qwen4, then applied to the test set. Age and sex subgroups were summarised by predicted positive rate and balanced accuracy. Weighted AUC uses WTMEC2YR; no design-based variance estimation was performed for the 300-person test sets, and subgroup estimates are descriptive. Analyses used Python 3.12 (pandas 2.3, scikit-learn 1.9, XGBoost 3.4, LightGBM 4.7) and R 4.6.1 (ggplot2 4.0.3).')
para(d, 'AUC differences between models were tested with the DeLong test for paired ROC curves. Calibration was further summarised by the calibration intercept and slope (a logistic model of the outcome on the logit of the predicted probability) and by calibration-in-the-large (slope fixed at 1). Balanced accuracy and Brier score 95% CIs came from 2,000 bootstrap resamples of the test set. Decision curves compared net benefit across threshold probabilities from 0.05 to 0.60. Subgroups were defined by sex, age group, race/ethnicity and education; balanced accuracy CIs within subgroups came from 1,000 bootstrap resamples. For the HbA1c sensitivity analysis, HbA1c was added to the eight features for diabetes only; the four trained models were refitted and both Qwen4 and Muse were queried again for the 292 test respondents with HbA1c available, and all comparisons used those 292 respondents. Few-shot stability was summarised as the mean and standard deviation of AUC and balanced accuracy across the three example sets, together with the proportion of respondents who received the same answer under all three sets. To assess split dependence of the trained models, the 300-person test split was repeated with 20 further random seeds (0–19) and the four models were refitted in each split.')
h2(d, '2.5 External validation')
para(d, 'NHANES 2017–2018 (cycle J; files DEMO_J, BPX_J, BMX_J, GHB_J, DIQ_J, DPQ_J, BPQ_J and SMQ_J) served as an external validation sample from a different cycle of the same survey. Outcomes and the eight features were defined as in Section 2.1, with two changes forced by the cycle: blood pressure came from the auscultatory readings (BPX_J, mean of up to three readings) instead of oscillometric readings, and antihypertensive use was BPQ050A = 1. For each outcome, 300 respondents were drawn at random, stratified by the outcome (seed 42). The four trained models fitted on the 2021–2023 training set were applied unchanged, and Qwen4-35B and Muse-30B answered the basic prompt zero-shot (Muse with low reasoning effort); no model was refitted on the 2017–2018 data. AUC 95% CIs came from 2,000 bootstrap resamples, and AUC differences from the DeLong test.')

h2(d, '2.6 Full-sample evaluation')
para(d, 'Because a single 300-person test set limits precision, the main comparison was repeated on the full analytic samples. Qwen4-35B answered the basic prompt for every respondent (4,963, 5,005 and 4,440 for the three outcomes). The four trained models were evaluated by five-fold stratified cross-validation on the same samples: each respondent received an out-of-fold predicted probability, with the same features and hyperparameters as in Section 2.2. AUC 95% CIs came from 1,000 bootstrap resamples. Survey-weighted AUC was accompanied by a 95% CI from balanced repeated replication (64 replicates, Fay coefficient 0.5) using the survey strata and PSU variables (SDMVSTRA, SDMVPSU), so that the design-based uncertainty of the weighted estimate is reported rather than assumed. AUC differences were tested with the DeLong test.')
h1(d, '3 Results')
h2(d, '3.1 Sample characteristics')
para(d, 'The analytic sample comprised 4,963 respondents for hypertension, 5,005 for diabetes and 4,440 for depression. Weighted mean age was about 49 years, 51% were female, and 62–65% were non-Hispanic White. Current smoking was 14.8–15.0% by weight. Weighted prevalence was 49.1% for hypertension, 13.2% for diabetes and 12.1% for depression; the corresponding unweighted prevalences were 55.0%, 16.2% and 12.5% (Table 1). The test sets contained 165, 49 and 38 positive respondents, respectively.')
h2(d, '3.2 Discrimination against traditional models')
para(d, 'Table 2 and Figure 1 compare the models on the same 300-person test sets. Among the trained models, logistic regression had the highest AUC for hypertension (0.772), diabetes (0.799) and depression (0.749); random forest, XGBoost and LightGBM were 0.687–0.792. Qwen4 with the basic prompt reached AUC 0.748, 0.771 and 0.664, and Muse reached 0.668, 0.747 and 0.676.')
para(d, 'Table 4 gives bootstrap CIs for the differences. For Qwen4 versus logistic regression, the AUC difference was 0.024 (95% CI −0.011 to 0.059) for hypertension and 0.028 (−0.025 to 0.081) for diabetes, both including zero, and 0.085 (0.029–0.146) for depression. For Muse versus logistic regression, the difference was 0.104 (0.053–0.156) for hypertension, 0.052 (−0.015 to 0.120) for diabetes and 0.073 (−0.018 to 0.168) for depression. Qwen4 exceeded Muse for hypertension (0.079, 0.023–0.134); the differences were 0.024 (−0.046 to 0.093) for diabetes and −0.012 (−0.088 to 0.065) for depression.')
para(d, 'DeLong tests point the same way. Qwen4 versus logistic regression: p = 0.160 for hypertension, 0.299 for diabetes and 0.006 for depression. Muse versus logistic regression: p < 0.001 for hypertension, 0.130 for diabetes and 0.123 for depression. Qwen4 versus Muse: p = 0.003 for hypertension, 0.516 for diabetes and 0.768 for depression.')
h2(d, '3.3 Binary classification at the default threshold')
para(d, 'Using its binary answer, Qwen4 (basic) had sensitivity 0.800 and specificity 0.556 for hypertension, 0.551 and 0.809 for diabetes, and 0.395 and 0.824 for depression; balanced accuracy was 0.678, 0.680 and 0.610 (Table 2). Logistic regression had balanced accuracy 0.721, 0.563 and 0.500, with sensitivity 0.812, 0.143 and 0.000; at this threshold it classified 3.7% of respondents as diabetic and none as depressed, against observed prevalences of 16.3% and 12.7%. The all-negative classifier reached accuracy 0.837 and 0.873 for diabetes and depression, showing that accuracy alone is uninformative for these outcomes.')
h2(d, '3.4 Prompt sensitivity of Qwen4')
para(d, 'Table 3 and Figure 2 show the effect of prompt wording. AUC changed little across prompts: for hypertension it was 0.748 (basic), 0.749 (definition) and 0.754 (few-shot); for diabetes 0.771, 0.779 and 0.735; for depression 0.664, 0.700 and 0.741. The definition prompt increased the predicted positive rate to 86.0% for hypertension and 50.3% for depression, against observed 55.0% and 12.7%; the few-shot prompt gave 61.7% and 29.3%. For diabetes, the definition prompt raised the positive rate from 25.0% to 40.7% and the few-shot prompt to 52.7%.')
h2(d, '3.5 Calibration and predicted positive rate')
para(d, 'Qwen4 over-predicted positive cases for all three outcomes (Figure 4): mean predicted probability was 0.615, 0.255 and 0.217 against observed 0.550, 0.163 and 0.127; Brier scores were 0.261, 0.175 and 0.198 (Table 2). Muse classified 71.0%, 38.7% and 28.7% of respondents positive and had Brier scores 0.320, 0.303 and 0.267. Table 5 and Figure 3 report independent Platt scaling: Brier scores fell to 0.207, 0.118 and 0.107, and mean predicted probabilities moved to 0.561, 0.158 and 0.133; AUC was unchanged (0.748, 0.771 and 0.664).')
para(d, 'The largest distortions appeared in age subgroups (Table 6, Figure 5). Among respondents aged 61–80 years, Qwen4 classified 88.3% and Muse 98.5% as hypertensive against an observed 73.7%; for diabetes, Muse classified 55.7% positive against 23.0% observed; for depression, 22.1% and 27.0% were classified positive against 10.7%. In the 20–40 age group, 13.0% (Qwen4) and 20.8% (Muse) were classified hypertensive against 23.4% observed. Sex subgroups are shown in Supplementary Table S3.')
para(d, 'Calibration slopes confirmed the miscalibration of raw LLM scores (Table S12). The calibration slope was 0.197, 0.260 and 0.149 for raw Qwen4 scores and 1.035, 1.214 and 1.003 after Platt scaling, against 0.984, 1.015 and 1.230 for logistic regression; calibration-in-the-large was −1.047, −1.608 and −2.039 for raw Qwen4 and −0.053, 0.044 and −0.053 after Platt scaling. Decision curves (Figure 6) agreed with the calibration results. At a threshold of 0.30, net benefit for hypertension was 0.384 for logistic regression, 0.360 for raw Qwen4, 0.377 after Platt scaling and 0.367 for Muse (treat all 0.357); for diabetes the values were 0.040, 0.016, 0.049 and 0.010; for depression −0.003, −0.039, 0.000 and −0.018. Raw Qwen4 and Muse fell below the treat-none line at thresholds above about 0.2 for diabetes and depression, whereas Platt-scaled Qwen4 and logistic regression stayed close to zero (lowest −0.003).')
h2(d, '3.6 Sensitivity and robustness analyses')
para(d, 'When HbA1c was added to the diabetes predictors (292 test respondents with HbA1c available), discrimination increased for every model: AUC rose from 0.772 to 0.941 for Qwen4, from 0.746 to 0.813 for Muse, from 0.799 to 0.952 for logistic regression, from 0.792 to 0.975 for random forest, from 0.784 to 0.962 for XGBoost and from 0.771 to 0.963 for LightGBM. Balanced accuracy at 0.5 rose from 0.683 to 0.844 for Qwen4 and from 0.721 to 0.878 for Muse, against 0.890 for logistic regression (Table S8). The two LLMs differed in how they used the value. Qwen4 over-classified positive cases further (32.5% positive against 16.8% observed; Brier 0.160), whereas Muse became close to the trained models (12.7% positive; Brier 0.041 against 0.037 for logistic regression). Trained models still had higher AUC than either LLM.')
para(d, 'Across three random few-shot example sets, mean AUC was 0.738 (SD 0.015) for hypertension, 0.764 (0.026) for diabetes and 0.702 (0.039) for depression; mean balanced accuracy was 0.672, 0.685 and 0.633. The predicted positive rate varied more than discrimination: 61.7–79.0% for hypertension, 52.7–64.7% for diabetes and 29.3–61.7% for depression. In all, 87.3%, 88.3% and 75.3% of respondents received the same answer under all three example sets (Table S9).')
para(d, 'The two 8B models performed below the larger models (Table S10). Qwen3-8B reached AUC 0.618, 0.704 and 0.616, and Llama-3.1-8B-Instruct 0.654, 0.723 and 0.622 for hypertension, diabetes and depression; balanced accuracy ranged from 0.496 to 0.653. Qwen3-8B over-classified positive cases for all three outcomes (75.0%, 59.7% and 55.0%); Llama-3.1-8B-Instruct over-classified for hypertension (63.0%) and diabetes (56.0%) but classified almost no one as depressed (0.7% against 12.7% observed).')
para(d, 'Balanced accuracy by sex and education is shown in Figure 7 and Table S13. Sex differences were small (0.544–0.728) and confidence intervals overlapped. For hypertension, Qwen4 was less accurate among respondents with less than high school (0.609, 95% CI 0.460–0.755) or high school education (0.545, 0.432–0.661) than among those with some college or more (0.695, 0.631–0.760); Muse showed the same ordering (0.651, 0.614 and 0.663). Confidence intervals overlapped. Education subgroups contained 32–62 respondents in the two lower groups and 205–206 in the some-college group.')

para(d, 'Three further checks are reported in the supplement. Across 20 random 300-person test splits, mean AUC of logistic regression was 0.776 (SD 0.031), 0.796 (0.027) and 0.716 (0.034) for hypertension, diabetes and depression; the other trained models had mean AUC 0.688–0.793 and SD 0.027–0.034 (Table S17). The single split used in the main analysis (0.772, 0.799, 0.749) lies within the range of splits for all three outcomes (0.716–0.844, 0.749–0.848 and 0.639–0.771 for logistic regression).')
para(d, 'The calibration slope of raw LLM scores was far below 1 for every model: 0.060, 0.071 and 0.057 for Muse, 0.033, 0.066 and 0.044 for Qwen3-8B, and 0.142, 0.217 and 0.211 for Llama-3.1-8B-Instruct, against 0.197, 0.260 and 0.149 for Qwen4 and 0.984, 1.015 and 1.230 for logistic regression (Table S18). Every LLM score was therefore over-confident, Muse and Qwen3-8B most of all. Both 8B models also had lower AUC than logistic regression for every outcome (DeLong p ≤ 0.018; Table S19).')
h2(d, '3.7 External validation')
para(d, 'The 2017–2018 test sets contained 168, 57 and 26 positive respondents for hypertension, diabetes and depression. Logistic regression reached AUC 0.801, 0.740 and 0.712, and the other trained models 0.663–0.792. Qwen4 reached 0.750 (95% CI 0.693–0.804), 0.653 (0.578–0.726) and 0.646 (0.527–0.763); DeLong p values against logistic regression were 0.004, <0.001 and 0.159. Qwen4 classified 61.3%, 28.0% and 20.3% of respondents positive against observed 56.0%, 19.0% and 8.7%, with Brier scores 0.270, 0.267 and 0.176 (Table S16). The pattern from the development cycle held: Qwen4 was below logistic regression for hypertension and diabetes and close to it for depression. In the 2017–2018 hypertension test set, 3 respondents with normal blood pressure reported a previous hypertension diagnosis (BPQ020 = 1) but had missing BPQ050A and were coded as untreated; excluding them changed AUC from 0.801 to 0.798 for logistic regression, from 0.750 to 0.746 for Qwen4 and from 0.656 to 0.655 for Muse. Muse-30B, answering the same external test sets with low reasoning effort, reached AUC 0.656 (95% CI 0.594–0.720), 0.660 (0.578–0.741) and 0.525 (0.398–0.656); DeLong p against logistic regression was <0.001, 0.017 and 0.004, and against Qwen4 <0.001, 0.804 and 0.035. It classified 65.7%, 39.3% and 28.3% of respondents positive against observed 56.0%, 19.0% and 8.7%, with Brier scores 0.330, 0.350 and 0.303 (Table S16). Muse was below logistic regression for all three outcomes.')
h2(d, '3.8 Full-sample evaluation')
para(d, 'On the full analytic samples, Qwen4 reached AUC 0.737 (95% CI 0.723–0.750) for hypertension, 0.737 (0.719–0.755) for diabetes and 0.657 (0.633–0.682) for depression, against 0.767, 0.792 and 0.701 for logistic regression; the other trained models reached 0.749–0.761, 0.781–0.791 and 0.663–0.698 (Table S20). With the full samples Qwen4 was below logistic regression for every outcome (differences 0.030, 0.055 and 0.044; DeLong p < 0.001 for each; Table S21), whereas the 300-person test sets could not separate the two models for hypertension and diabetes. The test-set point estimates (0.748, 0.771, 0.664) were close to the full-sample values, so the earlier null result reflected limited power rather than a different pattern. Survey-weighted AUC gave the same ordering: 0.747, 0.764 and 0.639 for Qwen4 against 0.780, 0.812 and 0.681 for logistic regression, with paired differences in weighted AUC (Qwen4 minus logistic) of −0.034 (95% CI −0.044 to −0.023), −0.048 (−0.063 to −0.032) and −0.042 (−0.064 to −0.020) from balanced repeated replication (64 replicates; Table S20). Balanced accuracy at 0.5 was 0.681, 0.639 and 0.595 for Qwen4 and 0.702, 0.552 and 0.505 for logistic regression; Qwen4 classified 61.4%, 25.8% and 16.7% of respondents positive against observed 55.0%, 16.2% and 12.5%.')
h1(d, '4 Discussion')
para(d, 'In three NHANES outcomes, open-source LLMs answering zero-shot did not outperform trained models on the same eight features. The size of the shortfall depended on the outcome and the model. On the 300-person test sets with continuous token-probability scores, the confidence interval for the difference between Qwen4 and logistic regression included zero for hypertension and diabetes, and excluded zero for depression; Muse was lower than logistic regression for hypertension, with confidence intervals including zero for diabetes and depression. Earlier comparisons that scored only Yes/No answers could not separate these cases, because the AUC of a binary answer equals its balanced accuracy. That matches a comparison in COVID-19 mortality prediction, where classical machine learning outperformed LLMs on high-dimensional tabular data [14], and reports that LLM decisions on tabular clinical tasks shift with prompt wording [15].')
para(d, 'Repeating the comparison on the full analytic samples resolved the ambiguity of the 300-person test sets. Qwen4 was below logistic regression for all three outcomes, but the absolute differences were small (0.030, 0.055 and 0.044) and the test-set estimates were within 0.035 of the full-sample values. The practical reading is unchanged: a 35B zero-shot LLM comes close to, but does not match, a trained logistic model on eight survey variables, and the shortfall is largest for diabetes and depression.')
para(d, 'The calibration analysis separates two kinds of error. Qwen4 over-predicted positive cases for all three outcomes, and the over-prediction was largest for diabetes (mean predicted probability 0.255 against 0.163 observed) and depression (0.217 against 0.127). Platt scaling fitted on a separate calibration sample reduced the Brier score by 0.054, 0.057 and 0.091 and brought mean predicted probabilities close to observed prevalence, while AUC stayed the same. Calibration therefore fixes the level of predicted risk but not the ordering of respondents. In practice, LLM scores can be turned into usable probabilities with a small labelled calibration sample, but a model with better discrimination cannot be obtained that way.')
para(d, 'The default 0.5 threshold misrepresented the trained models for the rarer outcomes. Logistic regression had high AUC for diabetes and depression but classified almost no one as positive at 0.5, because the base rate is low and the model is not tuned for balance. Qwen4 was less conservative at the same threshold. When the threshold was chosen on the training set, the balanced accuracy of logistic regression rose to 0.726 for diabetes and 0.704 for depression; for Qwen4 the calibration-sample threshold changed balanced accuracy little (0.682 and 0.608). Reporting AUC, calibration and threshold-dependent measures together is necessary for a fair comparison of LLM and trained models.')
para(d, 'Prompt wording shifted predicted positive rates far more than AUC. Adding the outcome definition raised the positive rate for hypertension from 64.0% to 86.0% and for depression from 20.3% to 50.3%, while AUC changed by +0.001 and +0.036. Few-shot examples raised depression AUC to 0.741 but lowered diabetes AUC to 0.735. No prompt format produced an LLM that beat logistic regression on all three outcomes. Studies that report one prompt should report its text and its positive rate alongside AUC.')
para(d, 'The largest distortions were in age subgroups. Among respondents aged 61–80 years, almost all were classified as hypertensive (88.3% for Qwen4, 98.5% for Muse, observed 73.7%), and Muse classified 55.7% as diabetic against 23.0% observed. Because the test set contained 122–137 respondents in this age band, these subgroup estimates are imprecise, but the direction is consistent with the overall positive-rate bias.')
para(d, 'The sensitivity analyses change how far these results extend. Adding HbA1c to the diabetes predictors raised Qwen4 AUC from 0.772 to 0.941, Muse from 0.746 to 0.813 and logistic regression from 0.799 to 0.952, so the models exploit a predictor when it is supplied and the primary comparison is not an artefact of withholding information from the LLM; the analysis also serves as a positive control for outcome leakage; the ordering of models was unchanged. Muse also moved from clear over-prediction (Brier 0.301) to near the trained models (0.041) once HbA1c was present, while Qwen4 stayed over-confident, which suggests that how an LLM maps a laboratory value onto a probability is not fixed by the value alone. Few-shot example choice moved predicted positive rates by up to 32 percentage points while AUC varied by 0.015–0.039, and for depression a quarter of respondents received a different answer under the three example sets. Both 8B models had lower AUC than the 30–35B models for every outcome. Model size may matter, but three models cannot establish a monotonic relation.')
para(d, 'The study has limitations. Each outcome was evaluated on a single 300-person test set, so subgroup estimates are imprecise and the confidence intervals do not reflect variability across splits. Only four open-source models (two large, two 8B), three quantization levels (UD-IQ4_XS, UD-Q3_K_XL and Q4_K_M) and zero-shot prompting were examined; fine-tuning, retrieval of similar profiles and larger proprietary models may perform differently. The calibration sample contained 300 respondents per outcome and was drawn from the training set; calibration estimates from a larger sample would be more stable. The eight features were chosen to be renderable as short text and to avoid outcome components; richer profiles, including laboratory panels and medication lists, were not tested. The HbA1c sensitivity analysis was restricted to 292 test respondents with HbA1c measured and was not repeated in the 2017–2018 sample, the 8B models received the basic prompt only, and the few-shot stability analysis used three example sets. The full-sample evaluation was done for Qwen4 only, not for Muse. The training-data cutoff of the two LLMs was not reported, so pre-training exposure to NHANES 2021–2023 cannot be excluded; such exposure would favour the LLMs and would not change the direction of the comparison. DeLong tests and bootstrap intervals treat the test set as a simple random sample. In the 300-person test sets, weighted AUC uses WTMEC2YR without design-based variance estimation, so it describes the test sample rather than the US population; the full-sample analysis added balanced repeated replication intervals. NHANES is cross-sectional, and the analysis makes no causal claim.')
para(d, 'The external sample also has limits. It comes from a different cycle, in which blood pressure was measured auscultatorily and the medication question differed, so measurement differences cannot be separated from population differences. The external test sets contained only 57 and 26 positive respondents for diabetes and depression, and no model was recalibrated on the external data.')
para(d, 'Conclusion. Open-source LLMs can produce usable zero-shot predictions for individual NHANES outcomes from a short text profile, and with continuous token-probability scores one model (Qwen4-35B) came within 0.03–0.06 AUC of logistic regression in the full samples. Discrimination was lower for depression and for Muse in hypertension, positive rates were miscalibrated, and calibration corrected the Brier score without improving discrimination. For individual-level prediction from structured survey data, trained models remain the appropriate default; LLM scores need a labelled calibration sample before they can be read as probabilities.')

h1(d, 'Declarations')
para(d, 'Ethics approval. The NHANES protocol was approved by the National Center for Health Statistics Research Ethics Review Board; the data are publicly available and de-identified. This secondary analysis of public data is exempt from further ethics review.', indent=False)
para(d, 'Data availability. NHANES 2021–2023 data are available from the National Center for Health Statistics (https://wwwn.cdc.gov/nchs/nhanes/). The derived analytic dataset, test sets, per-respondent model outputs, calibration sample outputs and derived tables are available from the corresponding author on reasonable request.', indent=False)
para(d, 'Code availability. Python 3.12 (pandas 2.3, scikit-learn 1.9, XGBoost 3.4, LightGBM 4.7); R 4.6.1 (ggplot2 4.0.3). Analysis scripts and prompt templates are available from the corresponding author on reasonable request.', indent=False)
para(d, 'Protocol and registration. No separate protocol was prepared for this analysis, and the study was not registered.', indent=False)
para(d, 'Funding. This research received no specific grant from any funding agency in the public, commercial, or not-for-profit sectors.', indent=False)
para(d, 'Conflict of interest. The author declares no competing interests.', indent=False)
para(d, 'Author contributions. Jinlu Yan is the sole author and corresponding author. He specified the research question, supervised the analysis, reviewed all results, and wrote the manuscript.', indent=False)
para(d, 'AI disclosure. AI tools (DeepSeek) were used to help design the analysis, write analysis and figure code, and draft and edit the manuscript. All outputs, numbers and references were checked by the author, who takes full responsibility for the content of the publication.', indent=False)

h1(d, 'References')
refs = [
 'Language models as blind estimators of real-world health data. arXiv:2612.02538 (2026).',
 'Grushina, D., Kuvshinova, K., Kostromina, A., Temirkhanov, A., Mitrovic, M., and Simakov, D. (2026). Do you even need more data? Rethinking LLM deployment for label-scarce tabular classification with TabLens. arXiv:2605.24417.',
 'Lundberg, S. M. and Lee, S.-I. (2017). A unified approach to interpreting model predictions. Advances in Neural Information Processing Systems 30, 4765–4774. arXiv:1705.07874.',
 'Lundberg, S. M., Erion, G., Chen, H., et al. (2020). From local explanations to global understanding with explainable AI for trees. Nature Machine Intelligence, 2, 56–67. https://doi.org/10.1038/s42256-019-0138-9',
 'Kim, S., Park, S., and Ryu, Y. (2026). Survey-weighted explainable gradient boosting for regional disparities in PHQ-9-defined depression in Korea: 2024 Korea Community Health Survey. Asian Nursing Research. https://doi.org/10.1016/j.anr.2026.10.004',
 'He, Y. and Ge, H. (2026). Service-access factors add predictive information for lifetime HIV testing among United States adults: a survey-weighted explainable machine-learning study. Frontiers in Public Health, 14, 1954519. https://doi.org/10.3389/fpubh.2026.1954519',
 'Li, S., He, J., Li, F., Jin, C., and Tian, H. (2026). Who is more likely to receive up-to-date lung cancer screening? Identifying key barriers using principal component analysis and SHAP modeling: a weighted cross-sectional analysis of the 2024 BRFSS. Frontiers in Public Health, 14, 1803742. https://doi.org/10.3389/fpubh.2026.1803742',
 'MacNell, N., Feinstein, L., Wilkerson, J., et al. (2023). Implementing machine learning methods with complex survey data: lessons learned on the impacts of accounting sampling weights in gradient boosting. PLOS ONE, 18(1), e0280387. https://doi.org/10.1371/journal.pone.0280387',
 'Dagdoug, M. and Haziza, D. (2026). Machine learning methods for finite-population parameter estimation in survey sampling. Annual Review of Statistics and Its Application. https://doi.org/10.1146/annurev-statistics-042925-080439',
 'National Center for Health Statistics. National Health and Nutrition Examination Survey, 2021–2023. https://wwwn.cdc.gov/nchs/nhanes/',
 'Collins, G. S., Moons, K. G. M., Dhiman, P., et al. (2024). TRIPOD+AI statement: updated guidance for reporting clinical prediction models that use regression or machine learning methods. BMJ, 385, e078378. https://doi.org/10.1136/bmj-2023-078378',
 'Gallifant, J., Afshar, M., Ameen, S., et al. (2025). The TRIPOD-LLM reporting guideline for studies using large language models. Nature Medicine, 31, 60–69. https://doi.org/10.1038/s41591-024-03425-5',
 'Jiang, L. Y., Liu, X. C., Nejatian, N. P., et al. (2023). Health system-scale language models are all-purpose prediction engines. Nature, 619, 357–362. https://doi.org/10.1038/s41586-023-06160-y',
 'Ghaffarzadeh-Esfahani, M., Ghaffarzadeh-Esfahani, M., Salahi-Niri, A., et al. (2025). Large language models versus classical machine learning performance in COVID-19 mortality prediction using high-dimensional tabular data. Scientific Reports, 15, 42712. https://doi.org/10.1038/s41598-025-26705-7',
 'Kuo, J.-R., Chen, G.-Y., Yap, X.-H. V., et al. (2026). Prompt-sensitive decision behavior of large language models in intensive care unit mortality prediction. Journal of Medical Internet Research, 28, e29701. https://doi.org/10.2196/29701',
 'Hager, P., Jungmann, F., Holland, R., et al. (2024). Evaluation and mitigation of the limitations of large language models in clinical decision-making. Nature Medicine, 30, 2613–2622. https://doi.org/10.1038/s41591-024-03097-1',
 'Wornow, M., Xu, Y., Thapa, R., et al. (2023). The shaky foundations of large language models and foundation models for electronic health records. npj Digital Medicine, 6, 135. https://doi.org/10.1038/s41746-023-00879-8',
 'Hegselmann, S., Buendia, A., Lang, H., Agrawal, M., Jiang, X., and Sontag, D. (2023). TabLLM: few-shot classification of tabular data with large language models. arXiv:2210.10723.',
 'Kearney, S., Yang, S., Wen, Z., et al. (2025). Enabling few-shot Alzheimer\'s disease diagnosis on biomarker data with tabular LLMs. Proceedings of ACM BCB 2025, pp. 1–10. https://doi.org/10.1145/3765612.3767229',
]
for i, r in enumerate(refs, 1):
    p = d.add_paragraph(); p.paragraph_format.left_indent = Cm(0.75); p.paragraph_format.first_line_indent = Cm(-0.75)
    p.paragraph_format.space_after = Pt(3); set_run(p.add_run(f'[{i}] {r}'), 9.5)

d.add_page_break(); h1(d, 'Tables')
table(d, T1, 'Table 1. Weighted characteristics of the NHANES 2021–2023 analytic samples.', 'Note. Values are weighted means or percentages using the examination weight WTMEC2YR. Samples exclude respondents with missing values on the eight features or the outcome. Current smoking: every day or some days (SMQ040 = 1 or 2).')
table(d, T2, 'Table 2. Discrimination and classification on the 300-person test sets.', 'Note. AUC, weighted AUC and Brier score use the continuous token-probability score for LLMs and the predicted probability for trained models; accuracy, balanced accuracy, sensitivity, specificity and MCC use the binary answer (the LLM’s Yes/No; predicted probability ≥0.5 for trained models). Observed prevalence: hypertension 55.0%, diabetes 16.3%, depression 12.7%.', fs=7.2)
table(d, T3, 'Table 3. Prompt sensitivity of Qwen4-35B on the same test sets.', 'Note. The definition prompt includes the outcome criteria; the few-shot prompt includes four labelled profiles from the training set.', fs=7.6)
table(d, T4, 'Table 4. AUC with bootstrap 95% confidence intervals and AUC differences.', 'Note. CIs are from 2,000 bootstrap resamples of the 300-person test set. Differences use the same resamples. Qwen4 = basic prompt; Muse = reasoning, low effort.', fs=7.2)
table(d, T5, 'Table 5. Independent calibration of Qwen4-35B basic-prompt scores.', 'Note. Platt scaling was fitted on a separate 300-person calibration sample drawn from the training set and applied to the test set. AUC is unchanged because the transform is monotone. For comparison, logistic-regression Brier scores were 0.192, 0.114 and 0.101.')
table(d, T6, 'Table 6. Predicted positive rate and balanced accuracy by age group.', 'Note. Observed positive is the proportion with the outcome in that age group of the test set. Balanced accuracy uses the binary answer.', fs=7.6)

d.add_page_break(); h1(d, 'Figures')
figure(d, os.path.join(BASE, "figures_v4", "Figure1_auc_comparison_preview.png"), 'Figure 1. AUC with 95% bootstrap confidence intervals for logistic regression, Qwen4-35B (basic prompt) and Muse-30B (reasoning, low effort) across three NHANES outcomes. Error bars are from 2,000 bootstrap resamples of the 300-person test set; numbers next to each estimate are AUC values.')
figure(d, os.path.join(BASE, "figures_v4", "Figure2_prompt_sensitivity_preview.png"), 'Figure 2. Prompt sensitivity of Qwen4-35B. (A) AUC and (B) proportion classified positive under the basic, definition and few-shot prompts; dashed lines in (B) mark the observed prevalence for each outcome.')
figure(d, os.path.join(BASE, "figures_v4", "Figure3_calibration_preview.png"), 'Figure 3. Calibration curves (quintiles of predicted probability) for logistic regression, raw Qwen4-35B scores and Qwen4-35B scores after independent Platt scaling. The diagonal is perfect calibration.')
figure(d, os.path.join(BASE, "figures_v4", "Figure4_positive_rate_preview.png"), 'Figure 4. Predicted positive rate for Qwen4-35B (basic) and Muse-30B (reasoning) against observed prevalence in the test sets; labels give the difference from observed prevalence in percentage points.')
figure(d, os.path.join(BASE, "figures_v4", "Figure5_age_subgroup_preview.png"), 'Figure 5. Predicted positive rate by age group for Qwen4-35B and Muse-30B against observed prevalence.')
figure(d, os.path.join(BASE, "figures_v4", "Figure6_decision_curve_preview.png"), 'Figure 6. Decision curves for logistic regression, Qwen4-35B (raw and Platt-scaled) and Muse-30B across threshold probabilities.')
figure(d, os.path.join(BASE, "figures_v4", "Figure7_subgroup_forest_preview.png"), 'Figure 7. Balanced accuracy with 95% bootstrap confidence intervals by sex and education for Qwen4-35B and Muse-30B.')

d.add_page_break(); h1(d, 'Appendix A. Prompt templates')
para(d, 'Basic prompt (Qwen4 and Muse).', bold=True, indent=False)
para(d, '“You are a health survey assistant. Based on the respondent profile below, predict whether this person has {hypertension | diabetes | depression}. Reply with exactly one word: Yes or No. Age: … Sex: … Race/ethnicity: … Education: … Income-to-poverty ratio: … BMI: … Waist circumference: … cm Current smoker: … Answer:”', indent=False)
para(d, 'Definition prompt (Qwen4).', bold=True, indent=False)
para(d, 'Same as the basic prompt with one added sentence: “Use the following definition: {a mean systolic blood pressure of 130 mmHg or higher, or a mean diastolic blood pressure of 80 mmHg or higher, or current use of antihypertensive medication | HbA1c of 6.5% or higher, or a self-reported diagnosis of diabetes | a Patient Health Questionnaire-9 (PHQ-9) score of 10 or higher}.”', indent=False)
para(d, 'Few-shot prompt (Qwen4).', bold=True, indent=False)
para(d, 'Same as the basic prompt preceded by four labelled profiles from the training set (two positive, two negative), each followed by “Answer: Yes” or “Answer: No”.', indent=False)
para(d, 'Model settings. Qwen4-35B-A3B: thinking disabled, temperature 0, max 4 tokens, top-10 log-probabilities requested. Muse-Glimmer-1.5-30B: reasoning effort low, temperature 0, max 600 tokens (retry at 900 if empty), top-20 log-probabilities requested, final answer scored.', indent=False)

T1.to_csv(os.path.join(PKG, 'Tables', 'table1_characteristics.csv'), index=False, encoding='utf-8-sig')
T2.to_csv(os.path.join(PKG, 'Tables', 'table2_main_performance.csv'), index=False, encoding='utf-8-sig')
T3.to_csv(os.path.join(PKG, 'Tables', 'table3_prompt_sensitivity.csv'), index=False, encoding='utf-8-sig')
T4.to_csv(os.path.join(PKG, 'Tables', 'table4_auc_ci.csv'), index=False, encoding='utf-8-sig')
T5.to_csv(os.path.join(PKG, 'Tables', 'table5_calibration.csv'), index=False, encoding='utf-8-sig')
T6.to_csv(os.path.join(PKG, 'Tables', 'table6_age_subgroups.csv'), index=False, encoding='utf-8-sig')
d.save(os.path.join(PKG, "Manuscript_zero-shot_LLM_NHANES.docx"))
print("english manuscript saved")


