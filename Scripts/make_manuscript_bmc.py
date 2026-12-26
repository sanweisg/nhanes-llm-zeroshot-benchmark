# -*- coding: utf-8 -*-
import copy, os
from docx import Document
from docx.shared import Pt

PKG = r"C:\Users\Administrator\Desktop\LLM_NHANES_投稿包"
SRC = os.path.join(PKG, "Manuscript_zero-shot_LLM_NHANES.docx")
DST = os.path.join(PKG, "Manuscript_BMC_MIDM.docx")

d = Document(SRC)
paras = d.paragraphs

def set_text(p, text):
    if not p.runs:
        p.add_run(text); return
    p.runs[0].text = text
    for r in p.runs[1:]:
        r.text = ''

ABSTRACT = {
 'Background:': 'Background: Large language models (LLMs) can read a row of survey data serialised as text and return a prediction without task-specific training. It is unclear how such predictions compare with trained models when both are scored as probability estimates and no outcome component is supplied as a predictor. We benchmarked two open-source LLMs (plus two 8B sensitivity models) against four trained models for three outcomes in NHANES 2021–2023.',
 'Methods:': 'Methods: We analysed adults aged 20 years or older. Eight features were used (age, sex, race/ethnicity, education, income-to-poverty ratio, BMI, waist circumference, current smoking); HbA1c, blood pressure and PHQ-9 items were excluded as outcome components. Each outcome had a stratified 300-person test set (seed 42); the remainder was the training set. Logistic regression, random forest, XGBoost and LightGBM were trained. Qwen4-35B-A3B answered three zero-shot prompts (basic, with definition, few-shot); Muse-Glimmer-1.5-30B answered the basic prompt with low reasoning effort. Scores came from the log-probabilities of the Yes and No tokens. Platt scaling used a separate 300-person calibration sample; AUC differences used the DeLong test.',
 'Results:': 'Results: Analytic samples were 4,963 (hypertension), 5,005 (diabetes) and 4,440 (depression). AUCs for logistic regression, Qwen4 and Muse were 0.772, 0.752 and 0.668 for hypertension; 0.799, 0.760 and 0.747 for diabetes; 0.749, 0.664 and 0.676 for depression. Qwen4 did not differ from logistic regression for hypertension (difference 0.020, 95% CI −0.014 to 0.052; p = 0.218) or diabetes (0.039, −0.014 to 0.092; p = 0.147), and was lower for depression (0.085, 0.029–0.146; p = 0.006). Qwen4 classified 64.0%, 25.0% and 20.3% positive against observed 55.0%, 16.3% and 12.7%; independent Platt scaling lowered Brier scores from 0.254, 0.176 and 0.198 to 0.207, 0.120 and 0.107 without changing AUC. On the full samples, Qwen4 reached 0.739, 0.735 and 0.657 against 0.767, 0.792 and 0.701 (p < 0.001 for all); in NHANES 2017–2018, 0.756, 0.651 and 0.646 against 0.801, 0.740 and 0.712.',
 'Conclusions:': 'Conclusions: Zero-shot LLMs did not outperform trained models on the same eight features. Positive rates were miscalibrated, and calibration corrected the Brier score but not discrimination. Trained models remain the appropriate default for individual-level prediction from structured survey data.',
}
HEADS = {
 '1 Introduction': 'Background',
 '2 Methods': 'Methods',
 '2.1 Data and outcomes': 'Data and outcomes',
 '2.2 Data split and traditional models': 'Data split and traditional models',
 '2.3 Large language models': 'Large language models',
 '2.4 Metrics and statistical analysis': 'Metrics and statistical analysis',
 '3 Results': 'Results',
 '3.1 Sample characteristics': 'Sample characteristics',
 '3.2 Discrimination against traditional models': 'Discrimination against traditional models',
 '3.3 Binary classification at the default threshold': 'Binary classification at the default threshold',
 '3.4 Prompt sensitivity of Qwen4': 'Prompt sensitivity of Qwen4',
 '3.5 Calibration and predicted positive rate': 'Calibration and predicted positive rate',
 '3.6 Sensitivity and robustness analyses': 'Sensitivity and robustness analyses',
 '4 Discussion': 'Discussion',
 'Declarations': 'Declarations',
 'References': 'References',
}
REF = {
 '[1]': '[1] Language models as blind estimators of real-world health data. arXiv:2612.02538. 2026.',
 '[2]': '[2] Do you even need more data? Rethinking LLM deployment for label-scarce tabular classification with TabLens. arXiv:2605.24417. 2026.',
 '[3]': '[3] Lundberg SM, Lee SI. A unified approach to interpreting model predictions. Adv Neural Inf Process Syst. 2017;30:4765–74.',
 '[4]': '[4] Lundberg SM, Erion G, Chen H, et al. From local explanations to global understanding with explainable AI for trees. Nat Mach Intell. 2020;2:56–67.',
 '[5]': '[5] Kim S, Park S, Ryu Y. Survey-weighted explainable gradient boosting for regional disparities in PHQ-9-defined depression in Korea: 2024 Korea Community Health Survey. Asian Nurs Res. 2026. https://doi.org/10.1016/j.anr.2026.10.004',
 '[6]': '[6] He Y, Ge H. Service-access factors add predictive information for lifetime HIV testing among United States adults: a survey-weighted explainable machine-learning study. Front Public Health. 2026. https://doi.org/10.3389/fpubh.2026.1954519',
 '[7]': '[7] Li S, He J, Li F, et al. Who is more likely to receive up-to-date lung cancer screening? Identifying key barriers using principal component analysis and SHAP modeling: a weighted cross-sectional analysis of the 2024 BRFSS. Front Public Health. 2026. https://doi.org/10.3389/fpubh.2026.1803742',
 '[8]': '[8] MacNell N, Feinstein L, Wilkerson J, et al. Implementing machine learning methods with complex survey data: lessons learned on the impacts of accounting sampling weights in gradient boosting. PLoS One. 2023;18(1):e0280387.',
 '[9]': '[9] Dagdoug M, Haziza D. Machine learning methods for finite-population parameter estimation in survey sampling. Annu Rev Stat Appl. 2026. https://doi.org/10.1146/annurev-statistics-042925-080439',
 '[10]': '[10] National Center for Health Statistics. National Health and Nutrition Examination Survey, 2021–2023. https://wwwn.cdc.gov/nchs/nhanes/. Accessed 25 Dec 2026.',
 '[11]': '[11] Collins GS, Moons KGM, Dhiman P, et al. TRIPOD+AI statement: updated guidance for reporting clinical prediction models that use regression or machine learning methods. BMJ. 2024;385:e078378.',
 '[12]': '[12] Gallifant J, Afshar M, Ameen S, et al. The TRIPOD-LLM reporting guideline for studies using large language models. Nat Med. 2025;31:60–9.',
 '[13]': '[13] Jiang LY, Liu XC, Nejatian NP, et al. Health system-scale language models are all-purpose prediction engines. Nature. 2023;619:357–62.',
 '[14]': '[14] Ghaffarzadeh-Esfahani M, Ghaffarzadeh-Esfahani M, Salahi-Niri A, et al. Large language models versus classical machine learning performance in COVID-19 mortality prediction using high-dimensional tabular data. Sci Rep. 2025;15.',
 '[15]': '[15] Kuo JR, Chen GY, Yap XHV, et al. Prompt-sensitive decision behavior of large language models in intensive care unit mortality prediction. J Med Internet Res. 2026;28:e29701.',
 '[16]': '[16] Hager P, Jungmann F, Holland R, et al. Evaluation and mitigation of the limitations of large language models in clinical decision-making. Nat Med. 2024;30:2613–22.',
 '[17]': '[17] Wornow M, Xu Y, Thapa R, et al. The shaky foundations of large language models and foundation models for electronic health records. npj Digit Med. 2023;6.',
 '[18]': '[18] Hegselmann S, Buendia A, Lang H, et al. TabLLM: few-shot classification of tabular data with large language models. arXiv:2210.10723. 2023.',
 '[19]': '[19] Kearney S, Yang S, Wen Z, et al. Enabling few-shot Alzheimer\'s disease diagnosis on biomarker data with tabular LLMs. In: Proceedings of ACM BCB 2025. 2025. https://doi.org/10.1145/3765612.3767229',
}
DECL = {
 'Ethics approval.': 'Ethics approval and consent to participate. The NHANES protocol was approved by the National Center for Health Statistics Research Ethics Review Board; the data are publicly available and de-identified. This secondary analysis of public data is exempt from further ethics review.',
 'Data availability.': 'Availability of data and materials. NHANES 2021–2023 data are available from the National Center for Health Statistics (https://wwwn.cdc.gov/nchs/nhanes/). The derived analytic dataset, test sets, per-respondent model outputs, calibration sample outputs and derived tables are available from the corresponding author on reasonable request.',
 'Code availability.': 'Code availability. Python 3.12 (pandas 2.3, scikit-learn 1.9, XGBoost 3.4, LightGBM 4.7); R 4.6.1 (ggplot2 4.0.3). Analysis scripts and prompt templates are available from the corresponding author on reasonable request.',
 'Conflict of interest.': 'Competing interests. The author declares no competing interests.',
 'Author contributions.': 'Authors\' contributions. Jinlu Yan is the sole author and corresponding author. He specified the research question, supervised the analysis, reviewed all results, and wrote the manuscript.',
 'AI disclosure.': 'AI use disclosure. AI tools (DeepSeek) were used to help design the analysis, write analysis and figure code, and draft and edit the manuscript. All outputs, numbers and references were checked by the author, who takes full responsibility for the content of the publication.',
}

n_abs = 0
for p in d.paragraphs:
    t = p.text.strip()
    for k, v in ABSTRACT.items():
        if t.startswith(k):
            set_text(p, v); n_abs += 1
    if t in HEADS:
        set_text(p, HEADS[t])
    for k, v in REF.items():
        if t.startswith(k + ' '):
            set_text(p, v)
    for k, v in DECL.items():
        if t.startswith(k):
            set_text(p, v)

# drop the article-type line used in the generic version
for p in list(d.paragraphs):
    if p.text.strip().startswith('Original Research; Tables:'):
        p._p.getparent().remove(p._p)

print('abstract replaced', n_abs)

# insert extra declarations after Ethics paragraph
def find_para(prefix):
    for p in d.paragraphs:
        if p.text.strip().startswith(prefix): return p
    return None

eth = find_para('Ethics approval and consent to participate.')
if eth is not None:
    newp = copy.deepcopy(eth._p)
    eth._p.addnext(newp)
    from docx.text.paragraph import Paragraph
    np_ = Paragraph(newp, eth._parent)
    set_text(np_, 'Consent for publication. Not applicable.')
ack = find_para('Funding.')
if ack is not None:
    newp = copy.deepcopy(ack._p)
    ack._p.addnext(newp)
    from docx.text.paragraph import Paragraph
    np_ = Paragraph(newp, ack._parent)
    set_text(np_, 'Acknowledgements. Not applicable.')
info = find_para('Authors\' contributions.')
if info is not None:
    newp = copy.deepcopy(info._p)
    info._p.addnext(newp)
    from docx.text.paragraph import Paragraph
    np_ = Paragraph(newp, info._parent)
    set_text(np_, 'Authors\' information. Jinlu Yan, School of Public Health, North China University of Science and Technology, Tangshan, Hebei, China. ORCID 0009-0002-5072-3509.')

# insert Conclusions heading before the 'Conclusion.' paragraph
for p in d.paragraphs:
    if p.text.strip().startswith('Conclusion. '):
        newp = copy.deepcopy(p._p)
        p._p.addprevious(newp)
        from docx.text.paragraph import Paragraph
        hp = Paragraph(newp, p._parent)
        set_text(hp, 'Conclusions')
        for r in hp.runs: r.bold = True
        break

# remove embedded figure images; replace with legends list
fig_legends = []
for p in d.paragraphs:
    if p._p.xpath('.//w:drawing'):
        fig_legends.append(p.text.strip())
for p in list(d.paragraphs):
    if p._p.xpath('.//w:drawing'):
        p._p.getparent().remove(p._p)

# append Additional files section at end
def add_para(text, bold=False):
    p = d.add_paragraph()
    r = p.add_run(text); r.bold = bold; r.font.size = Pt(11); r.font.name = 'Times New Roman'
    return p

add_para('Additional files', True)
add_para('Additional file 1: Supplementary Tables S1–S21 (DOCX). Full performance metrics, calibration, subgroups, TRIPOD+AI and TRIPOD-LLM checklists, HbA1c sensitivity (Qwen4-35B and Muse-30B), few-shot stability, 8B models, DeLong tests, calibration slopes, subgroup confidence intervals, decision curves, external validation in NHANES 2017–2018 and the full-sample evaluation.')
add_para('Additional file 2: Figures 1–7 (PDF and TIFF, 300 dpi).')
add_para('Additional file 3: Analysis scripts, derived datasets and prompts (ZIP).')

add_para('Figure legends', True)
for t in fig_legends:
    add_para(t)

d.save(DST)
print('saved', DST)

# report abstract word count
d2 = Document(DST)
ps = [p.text.strip() for p in d2.paragraphs if p.text.strip()]
i = ps.index('Abstract')
wc = sum(len(x.split()) for x in ps[i+1:i+5])
print('abstract words', wc)
