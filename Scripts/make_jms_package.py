# -*- coding: utf-8 -*-
import os, shutil
from docx import Document
from docx.shared import Pt, Cm
from docx.enum.text import WD_ALIGN_PARAGRAPH
from docx.oxml.ns import qn

PKG = r"C:\Users\Administrator\Desktop\LLM_NHANES_投稿包"
JMS = r"C:\Users\Administrator\Desktop\JMS_投稿包"
os.makedirs(JMS, exist_ok=True)

for d in ["Figures", "Tables", "Scripts", "Data"]:
    src = os.path.join(PKG, d); dst = os.path.join(JMS, d)
    if os.path.exists(dst): shutil.rmtree(dst)
    shutil.copytree(src, dst)
shutil.copy2(os.path.join(PKG, "Supplementary_Materials.docx"), os.path.join(JMS, "Supplementary_Materials.docx"))

def new_doc():
    doc = Document(); sec = doc.sections[0]
    sec.page_width, sec.page_height = Cm(21.0), Cm(29.7)
    sec.left_margin = sec.right_margin = Cm(2.2); sec.top_margin = sec.bottom_margin = Cm(2.2)
    st = doc.styles['Normal']; st.font.name = 'Times New Roman'; st.font.size = Pt(10.5)
    st.element.rPr.rFonts.set(qn('w:eastAsia'), '宋体')
    return doc

def para(doc, text, size=10.5, bold=False, align=None, indent=False):
    p = doc.add_paragraph(); p.paragraph_format.space_after = Pt(5)
    if align: p.alignment = align
    r = p.add_run(text); r.font.name = 'Times New Roman'; r.font.size = Pt(size); r.bold = bold
    r._element.get_or_add_rPr().rFonts.set(qn('w:eastAsia'), '宋体')
    return p

# ---------------- Cover letter ----------------
cl = new_doc()
para(cl, 'Cover Letter', 14, True, WD_ALIGN_PARAGRAPH.CENTER)
para(cl, '25 December 2026')
para(cl, 'To the Editor-in-Chief')
para(cl, 'Journal of Medical Systems')
para(cl, 'Dear Editor,')
para(cl, 'We submit the manuscript "Zero-Shot Prediction of Cardiometabolic and Mental Health Outcomes from National Survey Profiles by Open-Source Large Language Models: A Benchmark Against Traditional Machine Learning on NHANES 2021–2023" for consideration as an Original Research article.')
para(cl, 'The study asks a practical question for clinical decision support: when a large language model reads a short text profile of a survey respondent, how close does its zero-shot risk estimate come to a model trained on the same variables? We compared two open-source LLMs (Qwen4-35B-A3B and Muse-Glimmer-1.5-30B), with two 8B models as sensitivity analyses, against logistic regression, random forest, XGBoost and LightGBM for hypertension, diabetes and depression in NHANES 2021–2023. The eight predictors exclude HbA1c, blood pressure and PHQ-9 items because each is part of an outcome definition.')
para(cl, 'On the 300-person test sets, Qwen4 reached AUC 0.748, 0.771 and 0.664 against 0.772, 0.799 and 0.749 for logistic regression. On the full analytic samples, Qwen4 was below logistic regression for all three outcomes (AUC 0.737, 0.737 and 0.657 against 0.767, 0.792 and 0.701; DeLong p < 0.001), with survey-weighted AUC showing the same ordering. Both LLMs over-predicted positive cases; independent Platt scaling lowered Qwen4 Brier scores from 0.261, 0.175 and 0.198 to 0.207, 0.118 and 0.107 without changing AUC. In an external NHANES 2017–2018 sample, Qwen4 reached AUC 0.750, 0.653 and 0.646 against 0.801, 0.740 and 0.712 for logistic regression. Muse-30B, answering the same external test sets with low reasoning effort, reached AUC 0.656 (95% CI 0.594–0.720), 0.660 (0.578–0.741) and 0.525 (0.398–0.656); DeLong p against logistic regression was <0.001, 0.017 and 0.004, and against Qwen4 <0.001, 0.804 and 0.035. It classified 65.7%, 39.3% and 28.3% of respondents positive against observed 56.0%, 19.0% and 8.7%, with Brier scores 0.330, 0.350 and 0.303. Muse was below logistic regression for all three outcomes. Sensitivity analyses covered an HbA1c-inclusive model, few-shot example choice, calibration slopes, decision curves and 20 random test splits.')
para(cl, 'We believe the results are relevant to readers of the Journal because they define where LLM-based prediction systems currently stand against conventional models on structured health data, and what a system would need (calibration, subgroup monitoring) before such predictions could be used. The manuscript is not under consideration elsewhere. The author declares no competing interests and no specific funding. AI tools were used for analysis design, code and language editing, as stated in the manuscript.')
para(cl, 'Thank you for your consideration.')
para(cl, 'Sincerely,')
para(cl, 'Jinlu Yan', 11, True)
para(cl, 'ORCID: 0009-0002-5072-3509', 10.5)
para(cl, 'School of Public Health, North China University of Science and Technology, Tangshan, Hebei, China', 10.5)
para(cl, 'Email: jinlu@stu.ncst.edu.cn', 10.5)
cl.save(os.path.join(JMS, "Cover_Letter_JMS.docx"))

# ---------------- Checklist ----------------
doc = new_doc()
para(doc, 'Journal of Medical Systems（Springer）投稿清单', 14, True, WD_ALIGN_PARAGRAPH.CENTER)
para(doc, '稿件：Manuscript_JMS.docx（Springer 格式）；日期：2026-12-25', 9.5)
para(doc, '说明：Springer 官网本次访问返回 503，作者指南未能实时抓取；以下按 Springer 通用格式整理，投稿前请在期刊 Submission guidelines 页核对摘要词数、图表数量与参考文献样式。', 9.5)

para(doc, '1. 文件夹内容', 12, True)
para(doc, 'Manuscript_JMS.docx：主稿（含标题页、摘要 250 词、关键词 6 个、正文、声明、参考文献、6 张表、7 条图注、附录 A 提示词）。')
para(doc, 'Cover_Letter_JMS.docx：投稿信。')
para(doc, 'Supplementary_Materials.docx：补充表 S1–S21。')
para(doc, 'Figures/：7 幅图（PDF + 300 dpi TIFF）。')
para(doc, 'Tables/：6 张表 CSV（与正文表一致）。')
para(doc, 'Scripts/、Data/：分析脚本与派生数据（与 BMC 包相同）。')

para(doc, '2. 格式改动（相对英文原稿）', 12, True)
para(doc, '摘要：压缩为 250 词的结构化摘要（Background / Methods / Results / Conclusions），补入全样本与外部验证结果。')
para(doc, '关键词：6 个（Springer 一般要求 4–6 个）。')
para(doc, '章节：新增 "5 Conclusions"，原 Discussion 中的 Conclusion 段独立成节。')
para(doc, '声明：Springer 常用项，含 Ethics approval、Consent to participate、Consent for publication、Data availability、Code availability、Funding、Acknowledgements、Conflict of interest、Author contributions、AI disclosure。')
para(doc, '图：正文不嵌图，改为 7 条 Figure legends，图片单独上传。')
para(doc, '表：6 张三线表置于正文之后（Springer 接受表放文末）。')

para(doc, '3. 投稿前要在线核对的三项', 12, True)
para(doc, '1) 摘要词数上限（本文 250 词）与是否要求结构化。')
para(doc, '2) 图表数量上限、图片分辨率要求（本文 300 dpi TIFF + PDF）。')
para(doc, '3) 参考文献样式（本文为 Springer Basic 数字编号 [1] 格式）。')

para(doc, '4. 费用与路线', 12, True)
para(doc, 'Journal of Medical Systems 为 Springer 混合刊：选订阅路线（subscription）作者不付 APC；选开放获取（Open Choice）需付 APC。投稿时系统会让你选路线。')
para(doc, '若单位与 Springer 有协议，开放获取也可能减免，投稿前问图书馆。')

para(doc, '5. 常见退稿点与本稿对应', 12, True)
para(doc, '外部验证：已做 NHANES 2017–2018（Qwen4，300 人/结局）。')
para(doc, '单次划分：已补全样本评估与 20 次随机划分稳定性。')
para(doc, '目标泄漏：HbA1c、血压、PHQ-9 已剔除，并做加回 HbA1c 的敏感性分析。')
para(doc, '校准：独立 300 人校准集；校准斜率、决策曲线齐全。')
para(doc, '报告规范：TRIPOD+AI、TRIPOD-LLM 逐条对照（表 S6、S7）。')
doc.save(os.path.join(JMS, "JMS_投稿清单.docx"))
print("JMS package built")
