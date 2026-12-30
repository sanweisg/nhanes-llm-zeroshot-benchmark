# -*- coding: utf-8 -*-
import os, copy, shutil
from docx import Document
from docx.shared import Pt
from docx.enum.text import WD_ALIGN_PARAGRAPH
from docx.oxml.ns import qn
from docx.oxml import OxmlElement

PKG = r"C:\Users\Administrator\Desktop\LLM_NHANES_投稿包"
JMS = r"C:\Users\Administrator\Desktop\JMS_投稿包"
SRC = os.path.join(PKG, "Manuscript_zero-shot_LLM_NHANES.docx")
DST = os.path.join(JMS, "Manuscript_JMS.docx")

os.makedirs(JMS, exist_ok=True)
d = Document(SRC)

ABSTRACT = {
 'Background:': 'Background: Large language models (LLMs) can turn a survey row into text and return a prediction without task-specific training. Whether such predictions compare with models trained on the same variables, and whether they can be read as risks, is unclear.',
 'Methods:': 'Methods: We analysed NHANES 2021–2023 adults for hypertension, diabetes and depression with eight features excluding outcome components. Logistic regression, random forest, XGBoost and LightGBM were trained; Qwen4-35B-A3B answered three zero-shot prompts and Muse-Glimmer-1.5-30B one, scored from Yes/No token probabilities. The primary comparison used the full analytic samples (4,963, 5,005 and 4,440) with survey-weighted AUC and DeLong tests; 300-person test sets carried prompt, calibration and threshold analyses, and NHANES 2017–2018 provided external validation. A learning curve compared zero-shot LLMs with logistic regression trained on 50–2,000 labelled respondents.',
 'Results:': 'Results: On the full samples, Qwen4 reached AUC 0.737, 0.737 and 0.657 against 0.767, 0.792 and 0.701 for logistic regression (differences 0.030, 0.055 and 0.044; p < 0.001 for all); survey-weighted AUC gave the same ordering. On the test sets Qwen4 reached 0.748, 0.771 and 0.664 (difference from logistic regression p = 0.160, 0.299 and 0.006), and in 2017–2018 0.750, 0.653 and 0.646 against 0.801, 0.740 and 0.712. Qwen4 over-classified positive cases (64.0%, 25.0% and 20.3% against 55.0%, 16.3% and 12.7%); Platt scaling lowered Brier scores from 0.261, 0.175 and 0.198 to 0.207, 0.118 and 0.107 without changing AUC. Logistic regression trained on 300 labelled respondents matched zero-shot Qwen4.',
 'Conclusions:': 'Conclusions: Zero-shot LLMs ranked respondents slightly worse than trained models and their probabilities were miscalibrated. Calibration corrected the level of predicted risk but not the ranking; trained models remain the default.',
}

def set_text(p, text):
    if not p.runs:
        p.add_run(text); return
    p.runs[0].text = text
    for r in p.runs[1:]:
        r.text = ''

# 1. abstract
for p in d.paragraphs:
    t = p.text.strip()
    for k, v in ABSTRACT.items():
        if t.startswith(k):
            set_text(p, v)

# 2. remove article-type line
for p in list(d.paragraphs):
    if p.text.strip().startswith('Original Research; Tables:'):
        p._p.getparent().remove(p._p)

# 3. keywords -> 6 keywords
for p in d.paragraphs:
    if p.text.strip().startswith('Keywords:'):
        set_text(p, 'Keywords: large language models; zero-shot prediction; NHANES; calibration; clinical prediction models; benchmark')

# 4. conclusion paragraph -> new section 5
from docx.text.paragraph import Paragraph
concl = None
for p in d.paragraphs:
    if p.text.strip().startswith('Conclusion. '):
        concl = p; break
if concl is not None:
    txt = concl.text.strip()[len('Conclusion. '):]
    newp = copy.deepcopy(concl._p)
    concl._p.addprevious(newp)
    hp = Paragraph(newp, concl._parent)
    set_text(hp, '5 Conclusions')
    for r in hp.runs: r.bold = True
    set_text(concl, txt)
    # move external-limits paragraph before the new heading
    ext = None
    for p in d.paragraphs:
        if p.text.strip().startswith('The external sample also has limits.'):
            ext = p; break
    if ext is not None:
        hp._p.addprevious(ext._p)

# 5. declarations additions
def find_para(prefix):
    for p in d.paragraphs:
        if p.text.strip().startswith(prefix): return p
    return None

eth = find_para('Ethics approval.')
if eth is not None and find_para('Consent to participate.') is None:
    np_ = copy.deepcopy(eth._p); eth._p.addnext(np_)
    set_text(Paragraph(np_, eth._parent), 'Consent to participate. Not applicable; the analysis used public, de-identified data.')
    np2 = copy.deepcopy(eth._p); np_.addnext(np2)
    set_text(Paragraph(np2, eth._parent), 'Consent for publication. Not applicable.')

fund = find_para('Funding.')
if fund is not None and find_para('Acknowledgements.') is None:
    np_ = copy.deepcopy(fund._p); fund._p.addnext(np_)
    set_text(Paragraph(np_, fund._parent), 'Acknowledgements. Not applicable.')

# 6. drop embedded figures, keep legends
legends = []
for p in d.paragraphs:
    if p._p.xpath('.//w:drawing'):
        legends.append(p.text.strip())
for p in list(d.paragraphs):
    if p._p.xpath('.//w:drawing'):
        p._p.getparent().remove(p._p)

# 7. add data/code statement at end? already in declarations.
# continuous line numbers (reviewer convenience)
sec = d.sections[0]
sectPr = sec._sectPr
ln = OxmlElement('w:lnNumType')
ln.set(qn('w:countBy'), '1')
ln.set(qn('w:restart'), 'continuous')
sectPr.append(ln)
d.save(DST)

# word count
d2 = Document(DST)
ps = [p.text.strip() for p in d2.paragraphs if p.text.strip()]
i = ps.index('Abstract')
print('abstract words', sum(len(x.split()) for x in ps[i+1:i+5]))
print('saved', DST, 'legends', len(legends))
