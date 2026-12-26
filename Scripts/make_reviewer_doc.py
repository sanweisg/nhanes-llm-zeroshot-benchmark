# -*- coding: utf-8 -*-
import os
from docx import Document
from docx.shared import Pt, Cm
from docx.enum.text import WD_ALIGN_PARAGRAPH
from docx.oxml.ns import qn

JMS = r"C:\Users\Administrator\Desktop\JMS_投稿包"

def new_doc():
    doc = Document(); sec = doc.sections[0]
    sec.page_width, sec.page_height = Cm(21.0), Cm(29.7)
    sec.left_margin = sec.right_margin = Cm(2.2); sec.top_margin = sec.bottom_margin = Cm(2.2)
    st = doc.styles['Normal']; st.font.name = 'Times New Roman'; st.font.size = Pt(10.5)
    st.element.rPr.rFonts.set(qn('w:eastAsia'), '宋体')
    return doc

def para(doc, text, size=10.5, bold=False, align=None, space=4):
    p = doc.add_paragraph(); p.paragraph_format.space_after = Pt(space)
    if align: p.alignment = align
    r = p.add_run(text); r.font.name = 'Times New Roman'; r.font.size = Pt(size); r.bold = bold
    r._element.get_or_add_rPr().rFonts.set(qn('w:eastAsia'), '宋体')
    return p

d = new_doc()
para(d, 'Suggested Reviewers — Journal of Medical Systems', 14, True, WD_ALIGN_PARAGRAPH.CENTER)
para(d, '稿件：Zero-Shot Prediction of Cardiometabolic and Mental Health Outcomes from National Survey Profiles by Open-Source Large Language Models: A Benchmark Against Traditional Machine Learning on NHANES 2021–2023', 9.5)
para(d, '作者：Jinlu Yan（单作者）｜日期：2026-12-26', 9.5)

para(d, '说明', 12, True)
para(d, '以下三位是从 PubMed 2025–2026 年公开记录中挑选的真实研究者，姓名、单位、邮箱均取自其论文中的通讯作者信息，未做任何编造。三人与作者无合作关系、不在同一单位。若投稿系统要求填“First name / Last name / Email / Institution / Reason”，照下表抄录即可。', 9.8)
para(d, '注意：本刊 2026 年论文的作者 Hegselmann 亦在本文参考文献 [18]（TabLLM）中被引用，属正常学术引用，不构成利益冲突；如你希望完全避开被引作者，可用下面的备选 1 替换。', 9.8)

rows = [
    dict(n='推荐 1（校准与预测模型方法学）',
         first='Ben', last='Van Calster',
         aff='Department of Development and Regeneration, KU Leuven; Leuven Unit for Health Technology Assessment Research (LUHTAR), KU Leuven, Belgium',
         email='ben.vancalster@kuleuven.be',
         why='Methodologist on calibration and validation of clinical prediction models (calibration hierarchy; “Calibration: the Achilles heel of predictive analytics”; evaluation of performance measures for predictive AI, Lancet Digital Health 2025). The manuscript’s core is calibration of zero-shot LLM probability scores, calibration slope/intercept and full-sample validation.'),
    dict(n='推荐 2（LLM 用于表格/EHR 数据）',
         first='Stefan', last='Hegselmann',
         aff='Center of Digital Health, Berlin Institute of Health at Charité – Universitätsmedizin Berlin, Berlin, Germany',
         email='stefan.hegselmann@charite.de',
         why='Works on large language models applied to structured clinical/tabular data (TabLLM; “Large language models are powerful electronic health record encoders”, npj Digital Medicine 2026). Directly relevant to zero-shot LLM prediction from tabular survey profiles.'),
    dict(n='推荐 3（NHANES 机器学习预测）',
         first='Thien', last='Vu',
         aff='Artificial Intelligence Center for Health and Biomedical Research, National Institutes of Biomedical Innovation, Health and Nutrition (NIBIOHN), Osaka, Japan',
         email='thienvuyd01@gmail.com',
         why='Published machine-learning prediction of depressive disorder in NHANES (BMC Medical Informatics and Decision Making 2025), the same survey and one of the same outcomes; familiar with NHANES variable definitions and handling.'),
]
for r in rows:
    para(d, r['n'], 12, True)
    para(d, 'First name: ' + r['first'] + '    Last name: ' + r['last'])
    para(d, 'Email: ' + r['email'])
    para(d, 'Institution / address: ' + r['aff'])
    para(d, 'Reason: ' + r['why'])
    para(d, '')

para(d, '备选（如需替换）', 12, True)
para(d, '备选 1：Guilan Kong，National Institute of Health Data Science, Peking University, Beijing, China；Guilan.kong@hsc.pku.edu.cn；机器学习临床预测模型，2026 年在本刊发表术中过敏早期预警模型（J Med Syst 2026）。', 9.8)
para(d, '备选 2：Yosuke Yamagishi，Division of Radiology and Biomedical Engineering, Graduate School of Medicine, The University of Tokyo, Tokyo, Japan；yamagishi-yosuke0115@g.ecc.u-tokyo.ac.jp；LLM 用于临床数据标注与处理，2026 年在本刊发表 LLM 辅助清洗影像标签的论文（J Med Syst 2026）。', 9.8)
para(d, '')
para(d, '筛选规则（为什么是这三位）', 12, True)
for x in ['与稿件主题一一对应：一位校准/验证方法学、一位 LLM 表格数据、一位 NHANES 机器学习；',
          '均为近两年活跃的通讯作者，邮箱来自论文通讯作者栏，非猜测；',
          '与作者不同单位、无合著关系、无基金或利益往来；',
          '未选择本文明确批评或与其结论直接对立的研究者。']:
    para(d, '· ' + x, 9.8)
d.save(os.path.join(JMS, "Suggested_reviewers_JMS.docx"))
print('reviewer doc saved')
