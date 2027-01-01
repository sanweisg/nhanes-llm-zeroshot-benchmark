# -*- coding: utf-8 -*-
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
s = pd.read_csv(os.path.join(BASE, "v2_main_summary.csv"))
ci = pd.read_csv(os.path.join(BASE, "v2_auc_ci.csv"))
cal = pd.read_csv(os.path.join(BASE, "v2_calibration.csv"))
sg = pd.read_csv(os.path.join(BASE, "v2_subgroups.csv"))
yd = pd.read_csv(os.path.join(BASE, "v2_youden.csv"))
m = pd.read_csv(os.path.join(BASE, "llm_v2_muse.csv"))
outlab = {"HTN": "Hypertension", "DIAB": "Diabetes", "DEPR": "Depression"}

def fmt(x, n=3):
    if pd.isna(x): return "NA"
    return f"{x:.{n}f}"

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

def para(d, text, size=11, bold=False, italic=False, align=None, indent=True):
    p = d.add_paragraph()
    if align: p.alignment = align
    if indent: p.paragraph_format.first_line_indent = Cm(0.74)
    p.paragraph_format.space_after = Pt(6)
    set_run(p.add_run(text), size, bold, italic); return p

def h1(d, text):
    p = d.add_paragraph(); p.paragraph_format.space_before = Pt(12); p.paragraph_format.space_after = Pt(4)
    set_run(p.add_run(text), 12, True); return p

def borders(cell, top=None, bottom=None):
    tcPr = cell._tc.get_or_add_tcPr(); b = tcPr.find(qn('w:tcBorders'))
    if b is None: b = OxmlElement('w:tcBorders'); tcPr.append(b)
    for edge, sz in (('top', top), ('bottom', bottom)):
        if sz is not None:
            el = OxmlElement('w:' + edge); el.set(qn('w:val'), 'single'); el.set(qn('w:sz'), str(sz))
            el.set(qn('w:space'), '0'); el.set(qn('w:color'), '000000'); b.append(el)

def table(d, df, caption, note=None, fs=7.6):
    cp = d.add_paragraph(); cp.paragraph_format.space_before = Pt(8); cp.paragraph_format.space_after = Pt(3)
    set_run(cp.add_run(caption), 9.5, True)
    t = d.add_table(rows=len(df) + 1, cols=len(df.columns)); t.alignment = WD_TABLE_ALIGNMENT.CENTER
    for j, c in enumerate(df.columns):
        cell = t.cell(0, j); cell.text = ''; p = cell.paragraphs[0]; p.alignment = WD_ALIGN_PARAGRAPH.CENTER
        set_run(p.add_run(str(c)), fs, True)
    for i, (_, row) in enumerate(df.iterrows()):
        for j, v in enumerate(row):
            cell = t.cell(i + 1, j); cell.text = ''; p = cell.paragraphs[0]
            p.alignment = WD_ALIGN_PARAGRAPH.LEFT if j == 0 else WD_ALIGN_PARAGRAPH.CENTER
            set_run(p.add_run(str(v)), fs)
    for j in range(len(df.columns)):
        borders(t.cell(0, j), top=12, bottom=6); borders(t.cell(len(df), j), bottom=12)
    if note:
        np_ = d.add_paragraph(); np_.paragraph_format.space_before = Pt(2)
        set_run(np_.add_run(note), 8.0, italic=True)

# ---------------- Supplementary ----------------
sup = new_doc()
para(sup, 'Online Resource 1', 14, True, align=WD_ALIGN_PARAGRAPH.CENTER, indent=False)
para(sup, 'Journal of Medical Systems', 10.5, align=WD_ALIGN_PARAGRAPH.CENTER, indent=False)
para(sup, 'Supplementary tables S1–S30, figures S1–S4 and prompt texts', 11, align=WD_ALIGN_PARAGRAPH.CENTER, indent=False)
para(sup, 'Discrimination and calibration of zero-shot open-weight language models for predicting chronic conditions from survey data: a benchmark against trained models in NHANES 2021–2023', 10.5, italic=True, align=WD_ALIGN_PARAGRAPH.CENTER, indent=False)
para(sup, 'Jinlu Yan, ORCID 0009-0002-5072-3509, School of Public Health, North China University of Science and Technology, Tangshan, Hebei, China. Corresponding author: jinlu@stu.ncst.edu.cn', 10, align=WD_ALIGN_PARAGRAPH.CENTER, indent=False)
para(sup, 'Contents. Tables S1–S30 and Figures S1–S4. Tables: S1 full metrics of Qwen4-35B for all outcome–prompt combinations; S2 independent calibration; S3 sex subgroups; S4 Youden thresholds; S5 answer distribution of Muse-30B; S6 TRIPOD+AI checklist; S7 TRIPOD-LLM checklist; S8 HbA1c sensitivity analysis; S9 few-shot stability; S10 two 8B models; S11 DeLong tests; S12 calibration slope and intercept; S13 subgroup performance; S14 bootstrap confidence intervals; S15 decision curve net benefit; S16 external validation in NHANES 2017–2018; S17 stability across 20 random test splits; S18 calibration slopes for Muse-30B and the 8B models; S19 DeLong tests for the 8B models; S20 full-sample evaluation; S21 full-sample DeLong tests; S22 full test-set performance of all models; S23 positive rate and balanced accuracy by age group; S24 learning curve; S25 calibration in the full analytic samples; S26 transfer of the 2021–2023 calibration to 2017–2018; S27–S28 diabetes analyses excluding respondents with missing HbA1c; S29 Muse-30B test sets answered twice on two GPUs; S30 repeat stability of 20 borderline Muse-30B items. Figures: S1 positive rates; S2 positive rate by age group; S3 decision curves; S4 balanced accuracy by sex and education. Prompt texts follow Table S30.', 9.5, indent=False)

rows = []
for o in ["HTN", "DIAB", "DEPR"]:
    for pr, lab in [("basic", "Basic"), ("criteria", "With definition"), ("fewshot", "Few-shot")]:
        r = s[(s.outcome == o) & (s.model == f"Qwen4-35B ({pr})")].iloc[0]
        rows.append([outlab[o], lab, fmt(r.acc), fmt(r.bacc), fmt(r.sens), fmt(r.spec), fmt(r.ppv), fmt(r.npv), fmt(r.mcc), fmt(r.auc), fmt(r.auc_w), fmt(r.brier), fmt(r.yes_rate * 100, 1)])
S1 = pd.DataFrame(rows, columns=['Outcome', 'Prompt', 'Accuracy', 'Balanced accuracy', 'Sensitivity', 'Specificity', 'PPV', 'NPV', 'MCC', 'AUC', 'Weighted AUC', 'Brier', 'Positive (%)'])
table(sup, S1, 'Table S1. Full performance metrics of Qwen4-35B for all nine outcome–prompt combinations.', 'Note. AUC, weighted AUC and Brier use the continuous token-probability score; other measures use the 0.5 threshold. Observed prevalence: hypertension 55.0%, diabetes 16.3%, depression 12.7%.', fs=6.6)

rows = []
for _, r in cal.iterrows():
    rows.append([outlab[r.outcome], fmt(r.raw_brier), fmt(r.platt_brier), fmt(r.raw_auc), fmt(r.platt_auc), fmt(r.mean_p_raw), fmt(r.mean_p_platt), fmt(r.true)])
S2 = pd.DataFrame(rows, columns=['Outcome', 'Brier, raw', 'Brier, Platt', 'AUC, raw', 'AUC, Platt', 'Mean p, raw', 'Mean p, Platt', 'Observed'])
table(sup, S2, 'Table S2. Independent calibration of Qwen4-35B basic-prompt scores.', 'Note. Platt scaling was fitted on a 300-person calibration sample drawn from the training set and applied unchanged to the test set.')

sx = sg[sg.group == "SEX"].copy()
rows = []
for _, r in sx.iterrows():
    rows.append([outlab[r.outcome], 'Male' if r.level == '0' else 'Female', 'Qwen4-35B (basic)' if r.model == 'qwen' else 'Muse-30B (reasoning)',
                 str(int(r.n)), fmt(r.true_rate * 100, 1), fmt(r.pred_rate * 100, 1), fmt(r.bacc)])
S3 = pd.DataFrame(rows, columns=['Outcome', 'Sex', 'Model', 'n', 'Observed positive (%)', 'Predicted positive (%)', 'Balanced accuracy'])
table(sup, S3, 'Table S3. Sex subgroups: observed and predicted positive rates, and balanced accuracy at the 0.5 threshold.')

rows = []
for _, r in yd.iterrows():
    rows.append([outlab[r.outcome], r.model, fmt(r.youden_thr), fmt(r.train_youden_bacc), fmt(r.test_bacc_youden), fmt(r.test_yes_youden)])
S4 = pd.DataFrame(rows, columns=['Outcome', 'Model', 'Youden threshold', 'Balanced accuracy where threshold was chosen', 'Test balanced accuracy', 'Test positive rate'])
table(sup, S4, 'Table S4. Youden threshold selection and balanced accuracy on the test set.', 'Note. For trained models the threshold was chosen on the training set; for Qwen4-35B on the independent calibration sample. Muse-30B uses the 0.5 threshold.')

rows = []
for o in ["HTN", "DIAB", "DEPR"]:
    x = m[m.outcome == o]
    rows.append([outlab[o], str(len(x)), str(int((x.raw == 'Yes').sum())), str(int((x.raw == 'No').sum())), fmt(x.p_yes.mean()), str(int((x.max_tokens == 900).sum()))])
S5 = pd.DataFrame(rows, columns=['Outcome', 'n', 'Yes', 'No', 'Mean p_yes', 'Calls re-run at 900 tokens'])
table(sup, S5, 'Table S5. Answer distribution of Muse-30B (basic prompt, low reasoning effort).', 'Note. All 900 responses ended with Yes or No; finish_reason was stop in all calls.')

# ---------- S6-S15: added analyses ----------
tai = pd.read_csv(os.path.join(BASE, "tripod_ai_checklist_filled.csv"))
table(sup, tai, 'Table S6. TRIPOD+AI checklist (27 items; version 11 January 2024).', 'Note. Location refers to sections of the manuscript. Items marked not applicable have no counterpart in this study.', fs=6.6)
tllm = pd.read_csv(os.path.join(BASE, "tripod_llm_checklist_filled.csv"))
table(sup, tllm, 'Table S7. TRIPOD-LLM checklist (19 items).', 'Note. Location refers to sections of the manuscript.', fs=6.6)

hb = pd.read_csv(os.path.join(BASE, "v2_hba1c_sensitivity.csv"))
hb = hb[["model", "auc", "bacc", "brier", "yes_rate"]].copy()
hb.columns = ["Model", "AUC", "Balanced accuracy", "Brier", "Positive (%)"]
hb["AUC"] = hb["AUC"].map(lambda x: fmt(x)); hb["Balanced accuracy"] = hb["Balanced accuracy"].map(lambda x: fmt(x)); hb["Brier"] = hb["Brier"].map(lambda x: fmt(x)); hb["Positive (%)"] = hb["Positive (%)"].map(lambda x: fmt(x * 100, 1))
table(sup, hb, 'Table S8. HbA1c sensitivity analysis for diabetes (292 test respondents with HbA1c measured).', 'Note. HbA1c was added to the eight features; trained models were refitted and both Qwen4-35B and Muse-30B were queried again on the same 292 respondents.', fs=7.2)

fs_sum = pd.read_csv(os.path.join(BASE, "v2_fewshot_stability_summary.csv"))
fs_sum["exampleset"] = fs_sum["exampleset"].replace({"seed42 (main)": "Seed 42 (main)", "s101": "Seed 101", "s202": "Seed 202"})
fs_tab = fs_sum[["outcome", "exampleset", "auc", "bacc", "brier", "yes_rate"]].copy()
fs_tab["outcome"] = fs_tab["outcome"].map(outlab)
for c in ["auc", "bacc", "brier"]: fs_tab[c] = fs_tab[c].map(lambda x: fmt(x))
fs_tab["yes_rate"] = fs_tab["yes_rate"].map(lambda x: fmt(x * 100, 1))
fs_tab.columns = ["Outcome", "Example set", "AUC", "Balanced accuracy", "Brier", "Positive (%)"]
table(sup, fs_tab, 'Table S9. Few-shot stability of Qwen4-35B across three random example sets.', 'Note. Each example set contained two positive and two negative training profiles. The main analysis used seed 42; seeds 101 and 202 were drawn independently. The same answer under all three example sets was given by 77.7%, 78.3% and 58.0% of respondents (hypertension, diabetes, depression); pairwise agreement between seeds 101 and 202 was 87.3%, 88.3% and 75.3%.', fs=7.2)

sm = pd.read_csv(os.path.join(BASE, "v2_small_models_summary.csv"))
sm_tab = sm[["model", "outcome", "auc", "auc_lo", "auc_hi", "bacc", "brier", "yes_rate"]].copy()
sm_tab["outcome"] = sm_tab["outcome"].map(outlab)
for c in ["auc", "auc_lo", "auc_hi", "bacc", "brier"]: sm_tab[c] = sm_tab[c].map(lambda x: fmt(x))
sm_tab["yes_rate"] = sm_tab["yes_rate"].map(lambda x: fmt(x * 100, 1))
sm_tab.columns = ["Model", "Outcome", "AUC", "AUC 95% CI low", "AUC 95% CI high", "Balanced accuracy", "Brier", "Positive (%)"]
table(sup, sm_tab, 'Table S10. Two 8B models with the basic prompt (300-person test sets).', 'Note. Qwen3-8B: Q4_K_M, thinking disabled. Llama-3.1-8B-Instruct: Q4_K_M. Temperature 0, maximum 8 tokens.', fs=7.2)

dl = pd.read_csv(os.path.join(BASE, "v2_delong.csv"))
dl["outcome"] = dl["outcome"].map(outlab)
dl.columns = ["Outcome", "Comparison", "AUC 1", "AUC 2", "z", "p"]
table(sup, dl, 'Table S11. DeLong tests for paired AUC differences.', 'Note. Qwen4 = basic prompt; Muse = reasoning, low effort; logistic regression = best trained model.', fs=7.4)

cs = pd.read_csv(os.path.join(BASE, "v2_calibration_slope.csv"))
cs["outcome"] = cs["outcome"].map(outlab)
cs.columns = ["Outcome", "Model", "Calibration intercept", "Calibration slope", "Calibration-in-the-large"]
table(sup, cs, 'Table S12. Calibration intercept, calibration slope and calibration-in-the-large.', 'Note. Calibration slope from a logistic model of the outcome on the logit of the predicted probability; calibration-in-the-large fixes the slope at 1.', fs=7.4)

fw = pd.read_csv(os.path.join(BASE, "v2_fairness.csv"))
fw["outcome"] = fw["outcome"].map(outlab)
fw["model"] = fw["model"].replace({"qwen": "Qwen4-35B", "muse": "Muse-30B"})
fw["variable"] = fw["variable"].replace({"sex": "Sex", "edu3": "Education", "race": "Race/ethnicity"})
fw_tab = fw[["outcome", "variable", "level", "model", "n", "observed", "pred_rate", "bacc", "bacc_lo", "bacc_hi"]].copy()
for c in ["observed", "pred_rate", "bacc", "bacc_lo", "bacc_hi"]: fw_tab[c] = fw_tab[c].map(lambda x: fmt(x, 3) if not pd.isna(x) else "NA")
fw_tab.columns = ["Outcome", "Subgroup", "Level", "Model", "n", "Observed positive", "Predicted positive", "Balanced accuracy", "95% CI low", "95% CI high"]
table(sup, fw_tab, 'Table S13. Subgroup performance by sex, education and race/ethnicity (0.5 threshold).', 'Note. Balanced accuracy CIs from 1,000 bootstrap resamples within subgroup; some subgroups had 15-45 respondents.', fs=6.6)

bc = pd.read_csv(os.path.join(BASE, "v2_bacc_brier_ci.csv"))
bc["outcome"] = bc["outcome"].map(outlab)
bc_tab = bc.copy()
for c in ["bacc", "bacc_lo", "bacc_hi", "brier", "brier_lo", "brier_hi"]: bc_tab[c] = bc_tab[c].map(lambda x: fmt(x))
bc_tab.columns = ["Outcome", "Model", "Balanced accuracy", "BA 95% CI low", "BA 95% CI high", "Brier", "Brier 95% CI low", "Brier 95% CI high"]
table(sup, bc_tab, 'Table S14. Bootstrap 95% confidence intervals for balanced accuracy and Brier score.', 'Note. 2,000 bootstrap resamples of the 300-person test set.', fs=7.4)

dc = pd.read_csv(os.path.join(BASE, "v2_dca.csv"))
dc["outcome"] = dc["outcome"].map(outlab)
dc_tab = dc.copy()
for c in ["treat_all", "treat_none", "Logistic", "Qwen_raw", "Qwen_Platt", "Muse"]: dc_tab[c] = dc_tab[c].map(lambda x: fmt(x))
dc_tab.columns = ["Outcome", "Threshold", "Treat all", "Treat none", "Logistic", "Qwen4 raw", "Qwen4 Platt", "Muse-30B"]
table(sup, dc_tab, 'Table S15. Net benefit at each threshold probability (decision curve analysis).', 'Note. Net benefit = TP/n - FP/n x threshold/(1 - threshold).', fs=7.0)

# Table S16: external validation 2017-2018
ext_t = pd.read_csv(os.path.join(BASE, "external_2017_traditional.csv"))
ext_q = pd.read_csv(os.path.join(BASE, "external_2017_qwen_summary.csv"))
rows = []
for o in ["HTN", "DIAB", "DEPR"]:
    for m in ["Logistic", "Random forest", "XGBoost", "LightGBM"]:
        r = ext_t[(ext_t.outcome == o) & (ext_t.model == m)].iloc[0]
        rows.append([outlab[o], m, fmt(r.auc), fmt(r.bacc), fmt(r.brier), fmt(r.yes_rate * 100, 1)])
    r = ext_q[ext_q.outcome == o].iloc[0]
    rows.append([outlab[o], "Qwen4-35B", f"{r.auc:.3f} ({r.auc_lo:.3f}–{r.auc_hi:.3f})", fmt(r.bacc), fmt(r.brier), fmt(r.yes_rate * 100, 1)])
    if os.path.exists(os.path.join(BASE, "external_2017_muse_summary.csv")):
        ext_m = pd.read_csv(os.path.join(BASE, "external_2017_muse_summary.csv"))
        if len(ext_m) == 3:
            rm = ext_m[ext_m.outcome == o].iloc[0]
            rows.append([outlab[o], "Muse-30B", f"{rm.auc:.3f} ({rm.auc_lo:.3f}–{rm.auc_hi:.3f})", fmt(rm.bacc), fmt(rm.brier), fmt(rm.yes_rate * 100, 1)])
ext_tab = pd.DataFrame(rows, columns=["Outcome", "Model", "AUC (95% CI)", "Balanced accuracy", "Brier", "Positive (%)"])
table(sup, ext_tab, 'Table S16. External validation in NHANES 2017–2018 (300 respondents per outcome).', 'Note. Models were trained on the 2021–2023 training set and applied unchanged. Qwen4-35B answered the basic prompt zero-shot; Muse-30B answered it with low reasoning effort. Observed prevalence: hypertension 56.0%, diabetes 19.0%, depression 8.7%.', fs=7.2)



# ---------- S17-S19: added robustness analyses ----------
ms = pd.read_csv(os.path.join(BASE, "v2_multisplit_traditional_agg.csv"))
ms["outcome"] = ms["outcome"].map(outlab)
ms_tab = ms.copy()
for c in ["auc_mean", "auc_sd", "auc_min", "auc_max", "bacc_mean", "brier_mean"]: ms_tab[c] = ms_tab[c].map(lambda x: fmt(x))
ms_tab.columns = ["Outcome", "Model", "AUC mean", "AUC SD", "AUC min", "AUC max", "Balanced accuracy mean", "Brier mean"]
table(sup, ms_tab, 'Table S17. Stability of the trained models across 20 random 300-person test splits.', 'Note. Each split was stratified by the outcome; models were refitted on the remaining respondents. The main analysis used seed 42.', fs=7.4)

ce = pd.read_csv(os.path.join(BASE, "v2_calibration_slope_extra.csv"))
ce["outcome"] = ce["outcome"].map(outlab)
ce_tab = ce.copy()
for c in ["cal_intercept", "cal_slope", "citl"]: ce_tab[c] = ce_tab[c].map(lambda x: fmt(x))
ce_tab.columns = ["Outcome", "Model", "Calibration intercept", "Calibration slope", "Calibration-in-the-large"]
table(sup, ce_tab, 'Table S18. Calibration intercept, slope and calibration-in-the-large for Muse-30B and the two 8B models.', 'Note. Raw scores on the 300-person test sets; logistic regression is repeated for reference. Calibration slope from a logistic model of the outcome on the logit of the predicted probability.', fs=7.4)

d8 = pd.read_csv(os.path.join(BASE, "v2_delong_8b.csv"))
d8["outcome"] = d8["outcome"].map(outlab)
d8_tab = d8.copy()
for c in ["auc1", "auc2", "z", "p"]: d8_tab[c] = d8_tab[c].map(lambda x: fmt(x, 4) if x < 0.001 else fmt(x))
d8_tab.columns = ["Outcome", "Comparison", "AUC 1", "AUC 2", "z", "p"]
table(sup, d8_tab, 'Table S19. DeLong tests for the two 8B models against logistic regression.', 'Note. Test sets of 300 respondents; Qwen3-8B and Llama-3.1-8B-Instruct used the basic prompt.', fs=7.4)

# ---------- S20-S21: full-sample evaluation ----------
fs = pd.read_csv(os.path.join(BASE, "v2_fullsample_summary.csv"))
fs = pd.concat([fs, pd.read_csv(os.path.join(BASE, "v3_fullsample_muse_summary.csv"))], ignore_index=True)
fs["outcome"] = fs["outcome"].map(outlab)
fs_tab = fs[["outcome", "model", "n", "auc", "auc_lo", "auc_hi", "auc_w", "auc_w_lo", "auc_w_hi", "bacc", "brier", "yes_rate", "true_rate"]].copy()
for c in ["auc", "auc_lo", "auc_hi", "auc_w", "auc_w_lo", "auc_w_hi", "bacc", "brier", "yes_rate", "true_rate"]:
    fs_tab[c] = fs_tab[c].map(lambda x: fmt(x))
fs_tab["n"] = fs_tab["n"].astype(str)
fs_tab.columns = ["Outcome", "Model", "n", "AUC", "AUC low", "AUC high", "Weighted AUC", "wAUC low", "wAUC high", "Balanced accuracy", "Brier", "Positive rate", "Observed rate"]
table(sup, fs_tab, 'Table S20. Full-sample evaluation: Qwen4-35B and Muse-30B zero-shot against five-fold out-of-fold predictions of the trained models.', 'Note. AUC CIs from 1,000 bootstrap resamples; weighted AUC (WTMEC2YR) CIs from balanced repeated replication (64 replicates, Fay 0.5) using SDMVSTRA and SDMVPSU. Balanced accuracy, positive rate and observed rate use the 0.5 threshold. Muse-30B answered in a separate run on a different GPU (Table S29).', fs=6.6)

fdel = pd.read_csv(os.path.join(BASE, "v2_fullsample_delong.csv"))
fdel = pd.concat([fdel, pd.read_csv(os.path.join(BASE, "v3_fullsample_muse_delong.csv"))], ignore_index=True)
fdel["outcome"] = fdel["outcome"].map(outlab)
fdel_tab = fdel.copy()
for c in ["auc1", "auc2", "z"]: fdel_tab[c] = fdel_tab[c].map(lambda x: fmt(x, 3))
fdel_tab["p"] = fdel_tab["p"].map(lambda x: "<0.001" if x < 0.001 else fmt(x, 4))
fdel_tab.columns = ["Outcome", "Comparison", "AUC 1", "AUC 2", "z", "p"]
table(sup, fdel_tab, 'Table S21. DeLong tests on the full analytic samples.', 'Note. Trained models use out-of-fold predictions; Qwen4-35B and Muse-30B use the basic prompt.', fs=7.4)

h1(sup, 'Prompt texts')
para(sup, 'Basic prompt (Qwen4 and Muse): “You are a health survey assistant. Based on the respondent profile below, predict whether this person has {hypertension | diabetes | depression}. Reply with exactly one word: Yes or No. Age: … Sex: … Race/ethnicity: … Education: … Income-to-poverty ratio: … BMI: … Waist circumference: … cm Current smoker: … Answer:”', indent=False)
para(sup, 'Definition prompt (Qwen4): the basic prompt plus “Use the following definition: {a mean systolic blood pressure of 130 mmHg or higher, or a mean diastolic blood pressure of 80 mmHg or higher, or current use of antihypertensive medication | HbA1c of 6.5% or higher, or a self-reported diagnosis of diabetes | a Patient Health Questionnaire-9 (PHQ-9) score of 10 or higher}.”', indent=False)
para(sup, 'Few-shot prompt (Qwen4): the basic prompt preceded by four labelled profiles from the training set (two positive, two negative), each followed by “Answer: Yes” or “Answer: No”.', indent=False)
sup.save(os.path.join(PKG, "Supplementary_Materials.docx"))

# ---------------- Cover Letter ----------------
cl = new_doc()
para(cl, 'Cover Letter', 14, True, align=WD_ALIGN_PARAGRAPH.CENTER, indent=False)
para(cl, '25 December 2026', 11, indent=False)
para(cl, 'To the Editor-in-Chief', 11, indent=False)
para(cl, 'Dear Editor,', 11, indent=False)
para(cl, 'We submit the manuscript “Discrimination and calibration of zero-shot open-weight language models for predicting chronic conditions from survey data: a benchmark against trained models in NHANES 2021–2023” for consideration as an Original Research article.', 11)
para(cl, 'The study compares two open-source LLMs (Qwen4-35B-A3B and Muse-Glimmer-1.5-30B) with logistic regression, random forest, XGBoost and LightGBM for predicting hypertension, diabetes and depression from NHANES 2021–2023 profiles (300 test respondents per outcome). The eight predictors exclude HbA1c, blood pressure and PHQ-9 items because each is part of an outcome definition. LLM scores were derived from the log-probabilities of the Yes and No tokens, and calibration was fitted on a separate calibration sample drawn from the training set.', 11)
para(cl, 'Qwen4 with a basic prompt reached AUC 0.748 for hypertension, 0.771 for diabetes and 0.664 for depression, against 0.772, 0.799 and 0.749 for logistic regression. The AUC difference from logistic regression was 0.024 (95% CI −0.011 to 0.059) for hypertension, 0.028 (−0.025 to 0.081) for diabetes and 0.085 (0.029–0.146) for depression. Muse-30B reached 0.668, 0.747 and 0.676. Both LLMs over-predicted positive cases (Qwen4: 64.0%, 25.0% and 20.3% positive against observed 55.0%, 16.3% and 12.7%). Platt scaling on an independent calibration sample reduced Qwen4 Brier scores from 0.261, 0.175 and 0.198 to 0.207, 0.118 and 0.107 without changing AUC. Prompt wording changed positive rates more than AUC. Additional analyses tested AUC differences with the DeLong test, calibration slope and intercept, decision curves, subgroup balanced accuracy, few-shot stability across three example sets, an HbA1c sensitivity analysis, and two 8B models (Qwen3-8B and Llama-3.1-8B-Instruct). The comparison is also repeated on the full analytic samples (Qwen4 zero-shot against five-fold out-of-fold trained models: AUC 0.737, 0.737 and 0.657 against 0.767, 0.792 and 0.701; DeLong p < 0.001 for all three) and in the NHANES 2017–2018 cycle (Qwen4 AUC 0.750, 0.653 and 0.646; Muse-30B 0.656, 0.660 and 0.525, against 0.801, 0.740 and 0.712 for logistic regression). TRIPOD+AI and TRIPOD-LLM checklists are provided as Supplementary Tables S6 and S7.', 11)
para(cl, 'The study uses public, de-identified data, reports all results on the same 300-person test sets, and makes the analytic dataset, per-respondent model outputs, derived tables, figures and analysis scripts available from the corresponding author on reasonable request. The manuscript is not under consideration elsewhere. The author declares no competing interests and no specific funding. AI tools were used for analysis design, code and language editing, as stated in the manuscript.', 11)
para(cl, 'Thank you for your consideration.', 11, indent=False)
para(cl, 'Sincerely,', 11, indent=False)
para(cl, 'Jinlu Yan', 11, True, indent=False)
para(cl, 'ORCID: 0009-0002-5072-3509', 10.5, indent=False)
para(cl, 'School of Public Health, North China University of Science and Technology, Tangshan, Hebei, China', 10.5, indent=False)
para(cl, 'Email: jinlu@stu.ncst.edu.cn', 10.5, indent=False)
cl.save(os.path.join(PKG, "Cover_Letter.docx"))
print("supplementary + cover saved")

