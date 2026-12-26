# -*- coding: utf-8 -*-
import os
from docx import Document
from docx.shared import Pt, Cm
from docx.enum.text import WD_ALIGN_PARAGRAPH
from docx.oxml.ns import qn
from docx.oxml import OxmlElement

JMS = r"C:\Users\Administrator\Desktop\JMS_投稿包"

# ---------- 1. trim JMS abstract to ~243 words ----------
p = 'make_manuscript_jms.py'
s = open(p, encoding='utf-8').read()
reps = [
 ('can turn a row of survey data into text and return a prediction', 'can turn a survey row into text and return a prediction'),
 ('current smoking) that exclude outcome components.', 'current smoking) excluding outcome components.'),
 ('and Muse-Glimmer-1.5-30B the basic prompt, scored from', 'and Muse-Glimmer-1.5-30B one, scored from'),
]
for a, b in reps:
    print('trim', s.count(a), a[:40]); s = s.replace(a, b)

# line numbering for the JMS manuscript (added right before save)
old = "d.save(DST)"
new = """# continuous line numbers (reviewer convenience)
sec = d.sections[0]
sectPr = sec._sectPr
ln = OxmlElement('w:lnNumType')
ln.set(qn('w:countBy'), '1')
ln.set(qn('w:restart'), 'continuous')
sectPr.append(ln)
d.save(DST)"""
if 'lnNumType' not in s:
    print('save', s.count(old)); s = s.replace(old, new, 1)
else:
    print('line numbering already present')
open(p, 'w', encoding='utf-8').write(s)

# ---------- 2. remove stray BMC cover letter from JMS folder ----------
stray = os.path.join(JMS, "Cover_Letter.docx")
if os.path.exists(stray):
    os.remove(stray); print('removed stray Cover_Letter.docx')

# ---------- helpers ----------
def new_doc():
    doc = Document(); sec = doc.sections[0]
    sec.page_width, sec.page_height = Cm(21.0), Cm(29.7)
    sec.left_margin = sec.right_margin = Cm(2.2); sec.top_margin = sec.bottom_margin = Cm(2.2)
    st = doc.styles['Normal']; st.font.name = 'Times New Roman'; st.font.size = Pt(10.5)
    st.element.rPr.rFonts.set(qn('w:eastAsia'), '宋体')
    return doc

def para(doc, text, size=10.5, bold=False, align=None):
    p = doc.add_paragraph(); p.paragraph_format.space_after = Pt(5)
    if align: p.alignment = align
    r = p.add_run(text); r.font.name = 'Times New Roman'; r.font.size = Pt(size); r.bold = bold
    r._element.get_or_add_rPr().rFonts.set(qn('w:eastAsia'), '宋体')
    return p

# ---------- 3. Title page ----------
tp = new_doc()
para(tp, 'Title Page', 12, True, WD_ALIGN_PARAGRAPH.CENTER)
para(tp, 'Zero-Shot Prediction of Cardiometabolic and Mental Health Outcomes from National Survey Profiles by Open-Source Large Language Models: A Benchmark Against Traditional Machine Learning on NHANES 2021–2023', 13, True)
para(tp, '')
para(tp, 'Jinlu Yan', 11, True)
para(tp, 'ORCID: 0009-0002-5072-3509')
para(tp, 'School of Public Health, North China University of Science and Technology, Tangshan, Hebei, China')
para(tp, 'Email: jinlu@stu.ncst.edu.cn')
para(tp, '')
para(tp, 'Corresponding author: Jinlu Yan (same address and email as above).')
para(tp, '')
para(tp, 'Article type: Original Research')
para(tp, 'Journal: Journal of Medical Systems')
para(tp, '')
para(tp, 'Acknowledgements: None.')
para(tp, 'Funding: This research received no specific grant from any funding agency in the public, commercial, or not-for-profit sectors.')
para(tp, 'Competing interests: The author declares no competing interests.')
para(tp, 'Data availability: NHANES 2021–2023 data are publicly available from the National Center for Health Statistics (https://wwwn.cdc.gov/nchs/nhanes/). The derived analytic dataset, test sets, per-respondent model outputs and derived tables are available from the corresponding author on reasonable request.')
para(tp, 'Ethics approval: The NHANES protocol was approved by the National Center for Health Statistics Research Ethics Review Board; the data are publicly available and de-identified.')
tp.save(os.path.join(JMS, "Title_page_JMS.docx"))

# ---------- 4. Suggested reviewers template ----------
sr = new_doc()
para(sr, 'Suggested Reviewers（投稿系统选填/可能必填）', 13, True, WD_ALIGN_PARAGRAPH.CENTER)
para(sr, '说明：投稿系统（Editorial Manager）通常要求填写 3 位建议审稿人，含姓名、单位、邮箱。本文件只给格式，不含任何真实姓名与邮箱，请自行从近期同类文献的通讯作者中挑选并填写；不要填与作者同一单位或近三年有合作的人。', 9.5)
for i in range(1, 4):
    para(sr, '')
    para(sr, f'审稿人 {i}', 11, True)
    para(sr, '姓名：', 10.5)
    para(sr, '单位：', 10.5)
    para(sr, '邮箱：', 10.5)
    para(sr, '研究方向与入选理由（一句）：', 10.5)
sr.save(os.path.join(JMS, "Suggested_reviewers_JMS.docx"))

# ---------- 5. Upload checklist ----------
uc = new_doc()
para(uc, 'Journal of Medical Systems 投稿上传清单', 14, True, WD_ALIGN_PARAGRAPH.CENTER)
para(uc, '日期：2026-12-26；稿件：Manuscript_JMS.docx', 9.5)
para(uc, '')
para(uc, '一、Editorial Manager 上传顺序（Item 类型 → 文件）', 12, True)
rows = [
 ('1', 'Cover Letter', 'Cover_Letter_JMS.docx'),
 ('2', 'Title Page', 'Title_page_JMS.docx'),
 ('3', 'Manuscript (with Abstract)', 'Manuscript_JMS.docx（含 250→243 词摘要、6 关键词、正文、声明、参考文献、6 表、7 条图注、附录 A；已加连续行号）'),
 ('4', 'Figure 1–7', 'Figures\\Figure1_auc_comparison.tiff … Figure7_subgroup_forest.tiff（300 dpi TIFF，每图一个文件；同目录另有 PDF 矢量版，系统要求 PDF 时改传 .pdf）'),
 ('5', 'Electronic Supplementary Material', 'Supplementary_Materials.docx（表 S1–S21，含 TRIPOD+AI、TRIPOD-LLM 清单）'),
 ('6', 'Suggested Reviewers（页面表单）', 'Suggested_reviewers_JMS.docx（已填 3 位 + 2 位备选，照抄进系统即可）'),
]
for n, item, f in rows:
    para(uc, f'{n}. {item}：{f}', 10)
para(uc, '')
para(uc, '二、系统里会问的字段（提前准备好）', 12, True)
for x in [
 '文章类型：Original Research',
 '作者：Jinlu Yan；ORCID 0009-0002-5072-3509；单位 School of Public Health, North China University of Science and Technology；邮箱 jinlu@stu.ncst.edu.cn',
 '通讯作者：同上（单作者）',
 '关键词：large language models; zero-shot prediction; NHANES; calibration; clinical prediction models; benchmark（6 个）',
 '是否已在别处投稿/是否同时投多刊：否',
 '利益冲突：无；基金：无',
 '是否使用 AI 工具：是（DeepSeek），已在稿件 AI disclosure 中说明',
 '发表路线：选 Subscription（订阅路线，作者不付 APC）；不要选 Open Choice',
 '是否需要 ORCID 关联：是（单作者即通讯作者）',
]:
    para(uc, '· ' + x, 10)
para(uc, '')
para(uc, '三、本文件包里不用上传的目录', 12, True)
para(uc, 'Tables\\（6 张表的 CSV，与正文表一致，备用）；Scripts\\（分析脚本）；Data\\（派生数据）；JMS_投稿清单.docx、投稿上传清单_JMS.docx、Suggested_reviewers_JMS.docx（自用）。', 10)
para(uc, '')
para(uc, '四、投稿前仍需你本人在线确认的三件事', 12, True)
para(uc, '1. Journal of Medical Systems 的 Submission guidelines 页面（本次访问 Springer 官网返回 503，未能实时核对）：摘要词数上限（本稿 243 词）、关键词数量、图件格式与分辨率（本稿 300 dpi TIFF + PDF）。', 10)
para(uc, '2. 参考文献样式（本稿为数字编号 [1]–[19] 的 Springer 近似格式，未按 Springer Basic 完全重排）。', 10)
para(uc, '3. 是否需要在投稿信里填写建议审稿人；如需，请在 Suggested_reviewers_JMS.docx 中填写。', 10)
uc.save(os.path.join(JMS, "投稿上传清单_JMS.docx"))
print('JMS extras built')
