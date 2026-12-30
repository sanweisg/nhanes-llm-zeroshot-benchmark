# -*- coding: utf-8 -*-
import os
import pandas as pd
from docx import Document
from docx.shared import Pt, Cm
from docx.enum.text import WD_ALIGN_PARAGRAPH
from docx.enum.table import WD_TABLE_ALIGNMENT
from docx.oxml.ns import qn
from docx.oxml import OxmlElement

BASE = r"C:\Users\Administrator\Documents\deepseek-harness\default-workspace\nhanes_fairness"
PKG = r"C:\Users\Administrator\Desktop\LLM_NHANES_投稿包"
PATH = os.path.join(PKG, "Supplementary_Materials.docx")

ms = pd.read_csv(os.path.join(BASE, "v2_main_summary.csv"))
sg = pd.read_csv(os.path.join(BASE, "v2_subgroups.csv"))
lc = pd.read_csv(os.path.join(BASE, "v3_learning_curve.csv"))
OUTLAB = {"HTN": "Hypertension", "DIAB": "Diabetes", "DEPR": "Depression"}


def set_run(r, size=11, bold=False, italic=False):
    r.font.name = 'Times New Roman'; r._element.rPr.rFonts.set(qn('w:eastAsia'), '宋体')
    r.font.size = Pt(size); r.bold = bold; r.italic = italic; return r


def para(d, text, size=11, bold=False, italic=False, align=None, indent=True):
    p = d.add_paragraph()
    if align: p.alignment = align
    if indent: p.paragraph_format.first_line_indent = Cm(0.74)
    set_run(p.add_run(text), size, bold, italic); return p


def h1(d, text):
    p = d.add_paragraph(); p.paragraph_format.space_before = Pt(12); p.paragraph_format.space_after = Pt(4)
    set_run(p.add_run(text), 12, True); return p


def borders(cell, top=None, bottom=None):
    tcPr = cell._tc.get_or_add_tcPr()
    b = tcPr.find(qn('w:tcBorders'))
    if b is None:
        b = OxmlElement('w:tcBorders'); tcPr.append(b)
    for edge, sz in (("top", top), ("bottom", bottom)):
        if sz is not None:
            e = OxmlElement(f'w:{edge}'); e.set(qn('w:val'), 'single'); e.set(qn('w:sz'), str(sz))
            e.set(qn('w:space'), '0'); e.set(qn('w:color'), '000000'); b.append(e)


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

# update front-matter sentence
for p in d.paragraphs:
    if p.text.strip().startswith('Tables S1–S21 and prompt texts.'):
        t = p.text.replace('Tables S1–S21 and prompt texts.', 'Tables S1–S24, Figures S1–S4 and prompt texts. S22: full test-set performance of all models. S23: age-group predicted positive rate and balanced accuracy. S24: learning-curve data. Figures S1–S4: predicted positive rate, age subgroup, decision curves and subgroup forest.')
        for r in p.runs[1:]: r.text = ''
        if p.runs: p.runs[0].text = t
        break

h1(d, 'Supplementary Tables S22–S24')

# S22
rows = []
for o in ["HTN", "DIAB", "DEPR"]:
    for _, r in ms[ms.outcome == o].iterrows():
        rows.append([OUTLAB[o], r.model, f"{r.acc:.3f}", f"{r.bacc:.3f}", f"{r.sens:.3f}", f"{r.spec:.3f}", f"{r.mcc:.3f}",
                     f"{r.auc:.3f}", f"{r.auc_w:.3f}", f"{r.brier:.3f}", f"{r.yes_rate * 100:.1f}"])
S22 = pd.DataFrame(rows, columns=['Outcome', 'Model', 'Accuracy', 'Balanced accuracy', 'Sensitivity', 'Specificity', 'MCC', 'AUC', 'Weighted AUC', 'Brier', 'Positive (%)'])
table(d, S22, 'Table S22. Full test-set performance of all models (300-person test sets).', 'Note. AUC, weighted AUC and Brier score use the continuous score; accuracy, balanced accuracy, sensitivity, specificity and MCC use the binary answer (Yes/No for LLMs; predicted probability ≥0.5 for trained models). Weighted AUC uses WTMEC2YR without design-based variance estimation.')

# S23
rows = []
for _, r in sg[sg.group == 'ageg'].iterrows():
    rows.append([OUTLAB[r.outcome], r.level.replace('(17, 40]', '20–40').replace('(40, 60]', '41–60').replace('(60, 80]', '61–80'),
                 r.model, int(r.n), f"{r.true_rate * 100:.1f}", f"{r.pred_rate * 100:.1f}", f"{r.bacc:.3f}"])
S23 = pd.DataFrame(rows, columns=['Outcome', 'Age group', 'Model', 'n', 'Observed positive (%)', 'Classified positive (%)', 'Balanced accuracy'])
table(d, S23, 'Table S23. Predicted positive rate and balanced accuracy by age group.', 'Note. Age groups are defined on age at examination; respondents aged 20–40 years form the youngest group. Balanced accuracy uses the binary answer.')

# S24
rows = []
for _, r in lc.iterrows():
    rows.append([OUTLAB[r.outcome], int(r.n), int(r.n_rep), f"{r.auc_mean:.3f}", f"{r.auc_sd:.3f}" if pd.notna(r.auc_sd) else '—',
                 f"{r.auc_min:.3f}", f"{r.auc_max:.3f}"])
S24 = pd.DataFrame(rows, columns=['Outcome', 'Labelled respondents', 'Repeats', 'Mean AUC', 'SD', 'Minimum', 'Maximum'])
table(d, S24, 'Table S24. Learning curve: logistic regression trained on n labelled respondents and evaluated on the 300-person test sets.', 'Note. For n below the full training set, 20 random draws stratified by outcome were used; the last row of each outcome is the single fit on the full training set. Qwen4-35B zero-shot AUC was 0.748, 0.771 and 0.664 (Table 2).')

h1(d, 'Supplementary Figures')
figs = [
    ('Figure4_positive_rate_preview.png', 'Figure S1. Predicted and observed positive rates on the 300-person test sets. Points are the proportion classified positive (Qwen4-35B basic prompt, Muse-30B) and observed prevalence; labels are percentage-point differences.', 15.0),
    ('Figure5_age_subgroup_preview.png', 'Figure S2. Predicted positive rate by age group for Qwen4-35B and Muse-30B against observed prevalence.', 15.5),
    ('Figure6_decision_curve_preview.png', 'Figure S3. Decision curves for the three outcomes over threshold probabilities 0.05–0.60.', 15.5),
    ('Figure7_subgroup_forest_preview.png', 'Figure S4. Balanced accuracy by sex and education with 95% bootstrap confidence intervals.', 15.5),
]
for fn, cap, w in figs:
    p = d.add_paragraph(); p.alignment = WD_ALIGN_PARAGRAPH.CENTER
    p.add_run().add_picture(os.path.join(BASE, "figures_v4", fn), width=Cm(w))
    cp = d.add_paragraph(); set_run(cp.add_run(cap), 9.0)

d.save(PATH)
print('supplement extended', len(d.tables), 'tables')
