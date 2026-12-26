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
 'Background:': 'Background: Large language models (LLMs) can turn a survey row into text and return a prediction without task-specific training. How such predictions compare with trained models is unclear.',
 'Methods:': 'Methods: We analysed NHANES 2021–2023 adults for hypertension, diabetes and depression, using eight features (age, sex, race/ethnicity, education, income-to-poverty ratio, BMI, waist circumference, current smoking) excluding outcome components. Each outcome had a stratified 300-person test set (seed 42). Logistic regression, random forest, XGBoost and LightGBM were trained; Qwen4-35B-A3B answered three zero-shot prompts and Muse-Glimmer-1.5-30B one, scored from Yes/No token log-probabilities. AUC differences used the DeLong test; Platt scaling used a separate sample; comparisons were repeated on the full samples and in NHANES 2017–2018.',
 'Results:': 'Results: Analytic samples were 4,963, 5,005 and 4,440. On the test sets, AUC for logistic regression, Qwen4 and Muse was 0.772, 0.752 and 0.668 (hypertension), 0.799, 0.760 and 0.747 (diabetes), and 0.749, 0.664 and 0.676 (depression). Qwen4 classified 64.0%, 25.0% and 20.3% positive against 55.0%, 16.3% and 12.7%, and Platt scaling lowered Brier scores from 0.254, 0.176 and 0.198 to 0.207, 0.120 and 0.107 without changing AUC. On the full samples Qwen4 reached 0.739, 0.735 and 0.657 against 0.767, 0.792 and 0.701 (p < 0.001 for all). In NHANES 2017–2018, Qwen4 reached 0.756, 0.651 and 0.646 against 0.801, 0.740 and 0.712.',
 'Conclusions:': 'Conclusions: Zero-shot LLMs did not match trained models on the same eight features. Calibration corrected the Brier score but not discrimination. Trained models remain the appropriate default for individual-level prediction from structured survey data.',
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
if eth is not None:
    np_ = copy.deepcopy(eth._p); eth._p.addnext(np_)
    set_text(Paragraph(np_, eth._parent), 'Consent to participate. Not applicable; the analysis used public, de-identified data.')
    np2 = copy.deepcopy(eth._p); np_.addnext(np2)
    set_text(Paragraph(np2, eth._parent), 'Consent for publication. Not applicable.')

fund = find_para('Funding.')
if fund is not None:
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
