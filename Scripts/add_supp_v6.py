# -*- coding: utf-8 -*-
"""Append Tables S29-S30: Muse rerun on a second GPU and repeat stability."""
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
    if p.text.strip().startswith('Tables S1–S28'):
        t = p.text.replace('Tables S1–S28', 'Tables S1–S30').replace(
            'S28: the same exclusion on the test set.',
            'S28: the same exclusion on the test set. S29: Muse-30B test sets answered twice on two GPUs. S30: repeat stability of 20 borderline Muse-30B items.')
        for r in p.runs[1:]: r.text = ''
        if p.runs: p.runs[0].text = t
        break

h1(d, 'Supplementary Tables S29–S30')

a = pd.read_csv(os.path.join(BASE, "rental_muse_agreement.csv"))
lab = {"HTN": "Hypertension", "DIAB": "Diabetes", "DEPR": "Depression"}
rows = []
for _, r in a.iterrows():
    rows.append([lab[r.outcome], int(r.n), f"{r.agreement * 100:.1f}%", int(r.flipped),
                 f"{r.auc_local_4080:.3f}", f"{r.auc_rental_5090:.3f}", f"{r.auc_rental_5090 - r.auc_local_4080:+.3f}",
                 f"{r.brier_local:.3f}", f"{r.brier_rental:.3f}"])
table(d, pd.DataFrame(rows, columns=['Outcome', 'n', 'Answers identical', 'Items that changed', 'AUC first run', 'AUC second run', 'Change in AUC', 'Brier first run', 'Brier second run']),
      'Table S29. Muse-30B test sets answered twice on two GPUs.',
      'Note. The same 300-person test sets and the same prompt were sent twice, once on a laptop GPU and once on a rented GPU, with the same llama.cpp build and sampling settings (temperature 0). Agreement counts identical Yes/No answers; the continuous score is the Yes-token probability. The first run is the one used in Table 2. The Muse full-sample run used the rented GPU; on the 300 overlapping respondents its answers agreed with the first (laptop) run in 844 of 900 cases and with the second (rented) run in 899 of 900.', fs=7.4)

b = pd.read_csv(os.path.join(BASE, "rental_muse_determinism20.csv"))
rows = []
for col, lab2 in [("run1", "Repeat 1"), ("run2", "Repeat 2"), ("run3", "Repeat 3")]:
    rows.append([lab2, len(b), int((b[col] == b.first_rent).sum()), f"{(b[col] == b.first_rent).mean() * 100:.0f}%"])
rows.append(["Same questions, first run (reference)", len(b), len(b), "100%"])
table(d, pd.DataFrame(rows, columns=['Run', 'Items', 'Answers identical to first run', 'Agreement']),
      'Table S30. Repeat stability of 20 borderline Muse-30B items.',
      'Note. Items were chosen from the 57 test items whose answer changed between the two GPU runs (18 depression, 2 diabetes), so this is a selected, not random, subset; agreement here is a lower bound for typical items. Each repeat sent the identical prompt again on the same GPU.', fs=7.4)

d.save(PATH)
print('supplement extended to S30')
