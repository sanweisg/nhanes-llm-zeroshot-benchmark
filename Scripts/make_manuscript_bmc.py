# -*- coding: utf-8 -*-
import copy, os
from docx import Document
from docx.shared import Pt
from docx.text.paragraph import Paragraph

PKG = r"C:\Users\Administrator\Desktop\LLM_NHANES_投稿包"
SRC = os.path.join(PKG, "Manuscript_zero-shot_LLM_NHANES.docx")
DST = os.path.join(PKG, "Manuscript_BMC_MIDM.docx")

d = Document(SRC)


def set_text(p, text):
    if not p.runs:
        p.add_run(text); return
    p.runs[0].text = text
    for r in p.runs[1:]:
        r.text = ''


ABSTRACT = {
 'Background:': 'Background: Large language models (LLMs) can read a row of survey data serialised as text and return a prediction without task-specific training. It is unclear how such predictions compare with trained models when both are scored as probability estimates and no outcome component is supplied as a predictor. We benchmarked two open-weight LLMs against four trained models for three outcomes in NHANES 2021–2023.',
 'Methods:': 'Methods: We analysed adults aged 20 years or older. Eight features were used (age, sex, race/ethnicity, education, income-to-poverty ratio, BMI, waist circumference, current smoking); HbA1c, blood pressure and PHQ-9 items were excluded as outcome components. Logistic regression, random forest, XGBoost and LightGBM were trained. Qwen4-35B-A3B answered three zero-shot prompts and Muse-Glimmer-1.5-30B one, scored from Yes/No token probabilities. The primary comparison used the full analytic samples (4,963, 5,005 and 4,440) with survey-weighted AUC and DeLong tests; 300-person test sets carried prompt, calibration and threshold analyses, and NHANES 2017–2018 provided external validation. A learning curve compared zero-shot LLMs with logistic regression trained on 50–2,000 labelled respondents.',
 'Results:': 'Results: On the full samples, Qwen4 reached AUC 0.737, 0.737 and 0.657 and Muse 0.699, 0.690 and 0.637 against 0.767, 0.792 and 0.701 for logistic regression (differences 0.030, 0.055 and 0.044 for Qwen4; p < 0.001 for all); survey-weighted AUC gave the same ordering. On the test sets Qwen4 reached 0.748, 0.771 and 0.664 (difference from logistic regression p = 0.160, 0.299 and 0.006), and in 2017–2018 0.750, 0.653 and 0.646 against 0.801, 0.740 and 0.712. Qwen4 over-classified positive cases (64.0%, 25.0% and 20.3% against 55.0%, 16.3% and 12.7%); Platt scaling lowered Brier scores from 0.261, 0.175 and 0.198 to 0.207, 0.118 and 0.107 without changing AUC. Logistic regression trained on 300 labelled respondents matched zero-shot Qwen4.',
 'Conclusions:': 'Conclusions: Zero-shot LLMs ranked respondents slightly worse than trained models and their probabilities were miscalibrated. Calibration corrected the level of predicted risk but not the ranking; trained models remain the default.',
}

HEADS = {
 '1 Introduction': 'Background',
 '2 Methods': 'Methods',
 '2.1 Data and outcomes': 'Data and outcomes',
 '2.2 Data split and trained models': 'Data split and trained models',
 '2.3 Large language models and scoring': 'Large language models and scoring',
 '2.4 Metrics and statistical analysis': 'Metrics and statistical analysis',
 '2.5 External validation': 'External validation',
 '2.6 Full-sample evaluation and learning curve': 'Full-sample evaluation and learning curve',
 '2.7 Sensitivity analyses': 'Sensitivity analyses',
 '3 Results': 'Results',
 '3.1 Sample characteristics': 'Sample characteristics',
 '3.2 Discrimination on the full analytic samples': 'Discrimination on the full analytic samples',
 '3.3 Test-set evaluation and prompt sensitivity': 'Test-set evaluation and prompt sensitivity',
 '3.4 External validation in NHANES 2017–2018': 'External validation in NHANES 2017–2018',
 '3.5 Calibration of the Qwen4 scores': 'Calibration of the Qwen4 scores',
 '3.6 How many labelled respondents does zero-shot Qwen4 replace?': 'How many labelled respondents does zero-shot Qwen4 replace?',
 '3.7 Sensitivity and subgroup analyses': 'Sensitivity and subgroup analyses',
 '4 Discussion': 'Discussion',
 '5 Conclusions': 'Conclusions',
 'Declarations': 'Declarations',
 'References': 'References',
}

REF = {
 '[1]': '[1] Grushina D, Kuvshinova K, Kostromina A, et al. Do you even need more data? Rethinking LLM deployment for label-scarce tabular classification with TabLens. arXiv:2605.24417. 2026.',
 '[2]': '[2] Jiang LY, Liu XC, Nejatian NP, et al. Health system-scale language models are all-purpose prediction engines. Nature. 2023;619:357–62.',
 '[3]': '[3] Hager P, Jungmann F, Holland R, et al. Evaluation and mitigation of the limitations of large language models in clinical decision-making. Nat Med. 2024;30:2613–22.',
 '[4]': '[4] Wornow M, Xu Y, Thapa R, et al. The shaky foundations of large language models and foundation models for electronic health records. npj Digit Med. 2023;6:135.',
 '[5]': '[5] Ghaffarzadeh-Esfahani M, Ghaffarzadeh-Esfahani M, Salahi-Niri A, et al. Large language models versus classical machine learning performance in COVID-19 mortality prediction using high-dimensional tabular data. Sci Rep. 2025;15:42712.',
 '[6]': '[6] Brown KE, Yan C, Li Z, et al. Large language models are less effective at clinical prediction tasks than locally trained machine learning models. J Am Med Inform Assoc. 2025;32(5):811–22.',
 '[7]': '[7] Kuo JR, Chen GY, Yap XHV, et al. Prompt-sensitive decision behavior of large language models in intensive care unit mortality prediction for spontaneous intracerebral hemorrhage: comparative benchmarking study. J Med Internet Res. 2026;28:e29701.',
 '[8]': '[8] Collins GS, Moons KGM, Dhiman P, et al. TRIPOD+AI statement: updated guidance for reporting clinical prediction models that use regression or machine learning methods. BMJ. 2024;385:e078378.',
 '[9]': '[9] Gallifant J, Afshar M, Ameen S, et al. The TRIPOD-LLM reporting guideline for studies using large language models. Nat Med. 2025;31:60–9.',
 '[10]': '[10] National Center for Health Statistics. National Health and Nutrition Examination Survey, 2021–2023. https://wwwn.cdc.gov/nchs/nhanes/.',
 '[11]': '[11] Lundberg SM, Lee SI. A unified approach to interpreting model predictions. Adv Neural Inf Process Syst. 2017;30:4765–74.',
 '[12]': '[12] Lundberg SM, Erion G, Chen H, et al. From local explanations to global understanding with explainable AI for trees. Nat Mach Intell. 2020;2:56–67.',
 '[13]': '[13] Kim S, Park S, Ryu Y. Survey-weighted explainable gradient boosting for regional disparities in PHQ-9-defined depression in Korea: 2024 Korea Community Health Survey. Asian Nurs Res. 2026;20(5):493–503. https://doi.org/10.1016/j.anr.2026.10.004',
 '[14]': '[14] He Y, Ge H. Service-access factors add predictive information for lifetime HIV testing among United States adults: a survey-weighted explainable machine-learning study. Front Public Health. 2026;14:1954519.',
 '[15]': '[15] Li S, He J, Li F, et al. Who is more likely to receive up-to-date lung cancer screening? Identifying key barriers using principal component analysis and SHAP modeling: a weighted cross-sectional analysis of the 2024 BRFSS. Front Public Health. 2026;14:1803742.',
 '[16]': '[16] MacNell N, Feinstein L, Wilkerson J, et al. Implementing machine learning methods with complex survey data: lessons learned on the impacts of accounting sampling weights in gradient boosting. PLoS One. 2023;18(1):e0280387.',
 '[17]': '[17] Dagdoug M, Haziza D. Machine learning methods for finite-population parameter estimation in survey sampling. Annu Rev Stat Appl. 2026. https://doi.org/10.1146/annurev-statistics-042925-080439',
 '[18]': '[18] Ko SY, Huang TY, Huang MS, et al. Comparative analysis of large language models and machine learning for ASA classification using structured electronic health record data. J Med Syst. 2026;50:66.',
}

DECL = {
 'Ethics approval.': 'Ethics approval and consent to participate. The NHANES protocol was approved by the National Center for Health Statistics Research Ethics Review Board; the data are publicly available and de-identified. This secondary analysis used no participant contact and no identifiable information. Under Article 32 of the Measures for Ethical Review of Life Science and Medical Research Involving Human Subjects (2023), research using legally obtained public data, or anonymised data, that does not harm participants and does not involve sensitive personal information may be exempt from ethics review; the author determined that this study met those conditions, and it was therefore not submitted to the Medical Ethics Review Committee of North China University of Science and Technology.',
 'Data availability.': 'Availability of data and materials. NHANES 2021–2023 and 2017–2018 data are available from the National Center for Health Statistics (https://wwwn.cdc.gov/nchs/nhanes/). Analysis code is available at https://github.com/sanweisg/nhanes-llm-zeroshot-benchmark. The derived analytic dataset, test sets, per-respondent model outputs, calibration sample outputs and derived tables are available from the corresponding author on reasonable request and in the same repository.',
 'Code availability.': 'Code availability. Python 3.12 (pandas 2.3, scikit-learn 1.9, XGBoost 3.4, LightGBM 4.7); R 4.6.1 (ggplot2 4.0.3). Analysis scripts and prompt templates are available at the same repository and from the corresponding author on reasonable request.',
 'Conflict of interest.': 'Competing interests. The author declares no competing interests.',
 'Author contributions.': 'Authors\' contributions. Jinlu Yan is the sole author and corresponding author. He specified the research question, supervised the analysis, reviewed all results, and wrote the manuscript.',
 'AI disclosure.': 'AI use disclosure. AI tools (DeepSeek) were used to help design the analysis, write analysis and figure code, and draft and edit the manuscript; other large language models were used to check the manuscript and code for errors. All outputs, numbers and references were checked by the author, who takes full responsibility for the content of the publication.',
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

for p in list(d.paragraphs):
    if p.text.strip().startswith('Original Research; Tables:'):
        p._p.getparent().remove(p._p)

print('abstract replaced', n_abs)


def find_para(prefix):
    for p in d.paragraphs:
        if p.text.strip().startswith(prefix): return p
    return None


eth = find_para('Ethics approval and consent to participate.')
if eth is not None and find_para('Consent for publication.') is None:
    newp = copy.deepcopy(eth._p); eth._p.addnext(newp)
    set_text(Paragraph(newp, eth._parent), 'Consent for publication. Not applicable.')
info = find_para('Authors\' contributions.')
if info is not None and find_para('Authors\' information.') is None:
    newp = copy.deepcopy(info._p); info._p.addnext(newp)
    set_text(Paragraph(newp, info._parent), 'Authors\' information. Jinlu Yan, School of Public Health, North China University of Science and Technology, Tangshan, Hebei, China. ORCID 0009-0002-5072-3509.')

fig_legends = []
for p in d.paragraphs:
    if p._p.xpath('.//w:drawing'):
        fig_legends.append(p.text.strip())
for p in list(d.paragraphs):
    if p._p.xpath('.//w:drawing'):
        p._p.getparent().remove(p._p)


def add_para(text, bold=False):
    p = d.add_paragraph()
    r = p.add_run(text); r.bold = bold; r.font.size = Pt(11); r.font.name = 'Times New Roman'
    return p


add_para('Additional files', True)
add_para('Additional file 1: Supplementary Tables S1–S30 (DOCX). Full performance metrics, calibration, subgroups, TRIPOD+AI and TRIPOD-LLM checklists, HbA1c sensitivity, few-shot stability, 8B models, DeLong tests, calibration slopes, decision curves, external validation, the full-sample evaluation and the learning-curve data.')
add_para('Additional file 2: Supplementary Figures S1–S4 (PDF and TIFF, 600 dpi).')
add_para('Additional file 3: Analysis scripts, derived datasets and prompts (ZIP).')

add_para('Figure legends', True)
for t in fig_legends:
    add_para(t)

d.save(DST)
print('saved', DST)

d2 = Document(DST)
ps = [p.text.strip() for p in d2.paragraphs if p.text.strip()]
i = ps.index('Abstract')
print('abstract words', sum(len(x.split()) for x in ps[i+1:i+5]))
