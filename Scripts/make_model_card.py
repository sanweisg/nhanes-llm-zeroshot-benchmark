# -*- coding: utf-8 -*-
"""Model card and dataset datasheet (JMS encourages both)."""
import os
from docx import Document
from docx.shared import Pt, Cm
from docx.enum.text import WD_ALIGN_PARAGRAPH
from docx.oxml.ns import qn

JMS = r"C:\Users\Administrator\Desktop\JMS_投稿包"
PKG = r"C:\Users\Administrator\Desktop\LLM_NHANES_投稿包"

doc = Document()
sec = doc.sections[0]
sec.page_width, sec.page_height = Cm(21.0), Cm(29.7)
sec.left_margin = sec.right_margin = Cm(2.2)
sec.top_margin = sec.bottom_margin = Cm(2.0)
st = doc.styles['Normal']
st.font.name = 'Times New Roman'
st.font.size = Pt(10.5)
st.element.rPr.rFonts.set(qn('w:eastAsia'), '宋体')
st.paragraph_format.line_spacing = 1.25
st.paragraph_format.space_after = Pt(4)


def h1(t):
    p = doc.add_paragraph()
    r = p.add_run(t); r.bold = True; r.font.size = Pt(13); r.font.name = 'Times New Roman'
    r._element.get_or_add_rPr().rFonts.set(qn('w:eastAsia'), '宋体')


def h2(t):
    p = doc.add_paragraph()
    r = p.add_run(t); r.bold = True; r.font.size = Pt(11); r.font.name = 'Times New Roman'
    r._element.get_or_add_rPr().rFonts.set(qn('w:eastAsia'), '宋体')


def para(t):
    p = doc.add_paragraph()
    r = p.add_run(t); r.font.size = Pt(10.5); r.font.name = 'Times New Roman'
    r._element.get_or_add_rPr().rFonts.set(qn('w:eastAsia'), '宋体')


t = doc.add_paragraph(); t.alignment = WD_ALIGN_PARAGRAPH.CENTER
r = t.add_run('Model card and dataset datasheet')
r.bold = True; r.font.size = Pt(15); r.font.name = 'Times New Roman'
r._element.get_or_add_rPr().rFonts.set(qn('w:eastAsia'), '宋体')
p = doc.add_paragraph(); p.alignment = WD_ALIGN_PARAGRAPH.CENTER
r = p.add_run('Online Resource 2. Model card and dataset datasheet. Supplementary to: Discrimination and calibration of zero-shot open-weight language models for predicting chronic conditions from survey data: a benchmark against trained models in NHANES 2021–2023. Journal of Medical Systems')
r.italic = True; r.font.size = Pt(9.5); r.font.name = 'Times New Roman'
r._element.get_or_add_rPr().rFonts.set(qn('w:eastAsia'), '宋体')

p = doc.add_paragraph(); p.alignment = WD_ALIGN_PARAGRAPH.CENTER
r = p.add_run('Jinlu Yan, ORCID 0009-0002-5072-3509, School of Public Health, North China University of Science and Technology, Tangshan, Hebei, China. Corresponding author: jinlu@stu.ncst.edu.cn')
r.font.size = Pt(9.5); r.font.name = 'Times New Roman'
r._element.get_or_add_rPr().rFonts.set(qn('w:eastAsia'), '宋体')

h1('Part A. Model card')
h2('A1. Models evaluated')
para('Qwen4-35B-A3B (GGUF UD-IQ4_XS; llama.cpp build b13435; thinking disabled; temperature 0; at most 4 output tokens; context 4096). Muse-Glimmer-1.5-30B (GGUF UD-Q3_K_XL; same build; reasoning effort low; temperature 0; at most 600 output tokens, one truncated response re-run at 900; context 4096). Sensitivity models: Qwen3-8B and Llama-3.1-8B-Instruct (Q4_K_M, basic prompt only). Trained comparators: logistic regression, random forest (300 trees, depth 8, leaf 20), XGBoost (300 trees, depth 4, learning rate 0.05, row and column subsample 0.8), LightGBM (same as XGBoost), all with the eight features; survey weights were not used in model fitting.')
h2('A2. Intended use')
para('Research benchmark of zero-shot prediction from a short structured profile. Not a medical device; not intended for individual diagnosis, triage or treatment decisions. Any use as a risk estimate requires recalibration on a labelled sample and subgroup monitoring.')
h2('A3. Inputs and outputs')
para('Input: eight text lines (age, sex, race/ethnicity, education, income-to-poverty ratio, BMI, waist circumference, current smoking) plus the outcome name. Output: one word, Yes or No, and the probability of Yes from the log-probabilities of the top 10 (Qwen4) or top 20 (Muse) candidate tokens at the answer token. For Muse the probability is almost always below 0.01 or above 0.99.')
h2('A4. Performance (this study)')
para('300-person test sets, AUC: Qwen4 0.748, 0.771 and 0.664; Muse 0.668, 0.747 and 0.676; logistic regression 0.772, 0.799 and 0.749 (hypertension, diabetes, depression). Full analytic samples, AUC: Qwen4 0.737, 0.737 and 0.657 and Muse 0.699, 0.690 and 0.637 against 0.767, 0.792 and 0.701 for logistic regression. External NHANES 2017–2018: Qwen4 0.750, 0.653 and 0.646; Muse 0.656, 0.660 and 0.525; logistic regression 0.801, 0.740 and 0.712. Raw Qwen4 calibration slopes were 0.197, 0.260 and 0.149; after Platt scaling on a separate 300-person calibration sample the Brier score fell from 0.261, 0.175 and 0.198 to 0.207, 0.118 and 0.107 with AUC unchanged.')
h2('A5. Known limitations')
para('The models were run with one prompt template for Muse and three for Qwen4, zero-shot only. Token probabilities are not calibrated; positive rates were higher than observed prevalence (Qwen4 64.0%, 25.0% and 20.3% against 55.0%, 16.3% and 12.7%). Training-data cutoffs are not published, so pre-training exposure to NHANES cannot be excluded. Answers are not fully reproducible across hardware or repeated runs: re-running the 900 test calls on a different GPU reproduced 93.7% of answers, the full-sample run agreed with the test-set answers in 844 of 900 overlapping respondents, and 20 borderline items re-queried on the same GPU agreed with the first answer in 19, 19 and 15 of 20 repeats. DeLong tests and bootstrap intervals treat the test set as a simple random sample.')

h1('Part B. Dataset datasheet')
h2('B1. Dataset')
para('National Health and Nutrition Examination Survey (NHANES) 2021–2023 (cycle L; analytic sample) and 2017–2018 (cycle J; external validation). Public, de-identified files from the National Center for Health Statistics: DEMO, BPXO/BPX, BMX, GHB, DIQ, DPQ, BPQ and SMQ.')
h2('B2. Analytic samples')
para('Adults with non-missing values on the eight features and the outcome: hypertension 4,963; diabetes 5,005; depression 4,440. Respondents younger than 20 years with no education value were excluded. Weighted prevalence 49.1%, 13.2% and 12.1%; unweighted 55.0%, 16.2% and 12.5%.')
h2('B3. Outcomes')
para('Hypertension: mean systolic blood pressure at least 130 mmHg or diastolic at least 80 mmHg, or antihypertensive use (BPQ150 = 1). Diabetes: HbA1c at least 6.5% or self-reported diagnosis (DIQ010 = 1). Depression: PHQ-9 score at least 10 with all nine items answered. HbA1c, blood pressure, antihypertensive use and PHQ-9 items were excluded from the features because they are outcome components.')
h2('B4. Splits')
para('For each outcome, 300 respondents were drawn at random stratified by outcome (seed 42) as the test set; the remainder formed the training set; a separate 300-person calibration sample was drawn from the training set (seed 43). External validation used 300 respondents per outcome from 2017–2018 (seed 42). The full analytic samples were evaluated with five-fold out-of-fold predictions for the trained models and zero-shot answers for Qwen4-35B and Muse-30B; Muse-30B answered the full samples on a rented RTX 5090 in a separate run, and its answers agreed with the test-set run in 844 of the 900 overlapping respondents.')
h2('B5. Preprocessing and weights')
para('Age, sex, race/ethnicity (five categories), education (five categories), income-to-poverty ratio, BMI, waist circumference and current smoking were used as provided. Trained models used standardised continuous variables and one-hot categorical variables. The examination weight WTMEC2YR was used for descriptive estimates, survey-weighted AUC and balanced repeated replication (64 replicates, Fay coefficient 0.5, strata SDMVSTRA, PSU SDMVPSU).')
h2('B6. Uses and limits')
para('Suitable for methodological research on survey-based prediction, calibration and benchmarking. Cross-sectional data; no causal claim. NHANES is a complex sample, and unweighted model fitting is a deliberate choice that limits population-level interpretation of individual predictions.')
h2('B7. Access')
para('NHANES data: https://wwwn.cdc.gov/nchs/nhanes/. Analysis code, prompts, derived analytic datasets, test sets, per-respondent outputs and this model card: https://github.com/sanweisg/nhanes-llm-zeroshot-benchmark.')

for out in [os.path.join(JMS, "Model_card_and_Datasheet.docx"), os.path.join(PKG, "Model_card_and_Datasheet.docx")]:
    doc.save(out)
    print('saved', out)
