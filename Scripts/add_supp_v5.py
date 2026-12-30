# -*- coding: utf-8 -*-
"""Append Tables S25-S28: full-sample calibration, external calibration transfer, diabetes sensitivity with refit models."""
import os
import pandas as pd
from docx import Document
from docx.shared import Pt
from docx.enum.text import WD_ALIGN_PARAGRAPH
from docx.enum.table import WD_TABLE_ALIGNMENT
from docx.oxml.ns import qn
from docx.oxml import OxmlElement

BASE = r"C:\Users\Administrator\Documents\deepseek-harness\default-workspace\nhanes_fairness"
PKG = r"C:\Users\Administrator\Desktop\LLM_NHANES_投稿包"
PATH = os.path.join(PKG, "Supplementary_Materials.docx")


def set_run(r, size=11, bold=False, italic=False):
    r.font.name = 'Times New Roman'; r._element.rPr.rFonts.set(qn('w:eastAsia'), '宋体')
    r.font.size = Pt(size); r.bold = bold; r.italic = italic; return r


def borders(cell, top=None, bottom=None):
    tcPr = cell._tc.get_or_add_tcPr(); b = tcPr.find(qn('w:tcBorders'))
    if b is None:
        b = OxmlElement('w:tcBorders'); tcPr.append(b)
    for edge, sz in (("top", top), ("bottom", bottom)):
        if sz is not None:
            e = OxmlElement(f'w:{edge}'); e.set(qn('w:val'), 'single'); e.set(qn('w:sz'), str(sz))
            e.set(qn('w:space'), '0'); e.set(qn('w:color'), '000000'); b.append(e)


def h1(d, text):
    p = d.add_paragraph(); p.paragraph_format.space_before = Pt(12); p.paragraph_format.space_after = Pt(4)
    set_run(p.add_run(text), 12, True); return p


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


d = Document(PATH)
for p in d.paragraphs:
    if p.text.strip().startswith('Tables S1–S27'):
        t = p.text.replace('Tables S1–S27', 'Tables S1–S28').replace(
            'S27: diabetes analysis excluding 181 respondents with missing HbA1c and no self-report.',
            'S27: diabetes analysis excluding 181 respondents with missing HbA1c and no self-report, trained models refitted. S28: the same exclusion on the test set.')
        for r in p.runs[1:]: r.text = ''
        if p.runs: p.runs[0].text = t
        break

h1(d, 'Supplementary Tables S25–S28')

c = pd.read_csv(os.path.join(BASE, "v3_fullsample_calibration.csv"))
rows = []
for _, r in c.iterrows():
    rows.append(["Hypertension" if r.outcome == 'HTN' else "Diabetes" if r.outcome == 'DIAB' else "Depression",
                 r.model, int(r.n), f"{r.brier_raw:.3f}", f"{r.brier_cv_platt:.3f}", f"{r.cal_slope:.3f}", f"{r.cal_intercept:.3f}", f"{r.auc:.3f}"])
table(d, pd.DataFrame(rows, columns=['Outcome', 'Model', 'n', 'Brier, raw', 'Brier, cross-fitted Platt', 'Calibration slope', 'Calibration intercept', 'AUC']),
      'Table S25. Calibration in the full analytic samples.',
      'Note. Qwen4-35B answered the basic prompt for every respondent; trained models are five-fold cross-validated out-of-fold predictions. Calibration slope and intercept are from regressing the outcome on the logit of the predicted probability on the full sample. The cross-fitted Platt column is the Brier score after Platt scaling fitted within the training folds of the same five-fold split.')

c = pd.read_csv(os.path.join(BASE, "v3_external_calibration_transfer.csv"))
rows = []
for _, r in c.iterrows():
    rows.append(["Hypertension" if r.outcome == 'HTN' else "Diabetes" if r.outcome == 'DIAB' else "Depression",
                 int(r.n), f"{r.brier_qwen_raw:.3f}", f"{r.brier_qwen_cal:.3f}", f"{r.brier_logistic:.3f}",
                 f"{r.cal_slope_raw:.3f}", f"{r.cal_slope_cal:.3f}", f"{r.auc_qwen:.3f}"])
table(d, pd.DataFrame(rows, columns=['Outcome', 'n', 'Brier, Qwen4 raw', 'Brier, Qwen4 calibrated', 'Brier, logistic', 'Slope, raw', 'Slope, calibrated', 'AUC, Qwen4']),
      'Table S26. Transfer of the 2021–2023 calibration to the external NHANES 2017–2018 sample.',
      'Note. The Platt parameters were fitted on the 300-person calibration sample drawn from the 2021–2023 training set (seed 43) and applied unchanged to the 2017–2018 external test sets. AUC is unchanged by the monotone transform.')

# S27 full sample, refit
c = pd.read_csv(os.path.join(BASE, "v3_diabetes_missing_fullsample_refit_summary.csv"))
dl = pd.read_csv(os.path.join(BASE, "v3_diabetes_missing_fullsample_refit_delong.csv"))
brr = pd.read_csv(os.path.join(BASE, "v3_diabetes_missing_fullsample_refit_brr.csv"))
rows = []
for _, r in c.iterrows():
    pv = dl[(dl.comparison == f"Logistic vs {r.model}")].iloc[0].p if r.model != 'Logistic' else None
    rows.append([r.model, int(r.n), f"{r.auc:.3f}", f"{r.auc_w:.3f}", f"{r.auc_w_lo:.3f}–{r.auc_w_hi:.3f}", f"{r.brier:.3f}",
                 f"{r.yes_rate * 100:.1f}", ("—" if pv is None else ("<0.001" if pv < 0.001 else f"{pv:.3f}"))])
table(d, pd.DataFrame(rows, columns=['Model', 'n', 'AUC', 'Survey-weighted AUC', 'wAUC 95% CI', 'Brier', 'Classified positive (%)', 'DeLong p vs logistic']),
      'Table S27. Full-sample diabetes analysis excluding respondents with missing HbA1c and no self-reported diagnosis (n = 181); trained models refitted.',
      f'Note. Analytic sample 5,005 minus 181 = 4,824 respondents (812 events). The four trained models were refitted on the training folds without these respondents (five-fold out-of-fold predictions); Qwen4-35B and Muse-30B answers were reused. Paired survey-weighted difference (Qwen4 minus logistic) {brr["diff"].iloc[0]:.3f} (95% CI {brr["lo"].iloc[0]:.3f} to {brr["hi"].iloc[0]:.3f}) from balanced repeated replication (64 replicates, Fay 0.5).')

# S28 test set, refit
c = pd.read_csv(os.path.join(BASE, "v3_diabetes_missing_test_refit_summary.csv"))
dl = pd.read_csv(os.path.join(BASE, "v3_diabetes_missing_test_refit_delong.csv"))
rows = []
for _, r in c.iterrows():
    pv = dl[(dl.comparison == f"Logistic vs {r.model}")].iloc[0].p if r.model != 'Logistic' else None
    rows.append([r.model, int(r.n), f"{r.auc:.3f}", f"{r.auc_lo:.3f}–{r.auc_hi:.3f}", f"{r.brier:.3f}", f"{r.yes_rate * 100:.1f}",
                 ("—" if pv is None else ("<0.001" if pv < 0.001 else f"{pv:.3f}"))])
table(d, pd.DataFrame(rows, columns=['Model', 'n', 'AUC', 'AUC 95% CI', 'Brier', 'Classified positive (%)', 'DeLong p vs logistic']),
      'Table S28. Diabetes test-set analysis excluding the 8 test respondents with missing HbA1c and no self-reported diagnosis (n = 292); trained models refitted.',
      'Note. The four trained models were refitted on the training set without the 181 respondents; Qwen4-35B and Muse-30B answers were reused. AUC 95% CIs from 2,000 bootstrap resamples.')

d.save(PATH)
print('supplement extended to S28;', len(d.tables), 'tables')
