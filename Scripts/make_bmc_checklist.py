# -*- coding: utf-8 -*-
from docx import Document
from docx.shared import Pt, Cm
from docx.enum.text import WD_ALIGN_PARAGRAPH
from docx.oxml.ns import qn

out = r"C:\Users\Administrator\Desktop\LLM_NHANES_投稿包\BMC_MIDM_投稿清单.docx"
doc = Document(); sec = doc.sections[0]
sec.page_width, sec.page_height = Cm(21.0), Cm(29.7)
sec.left_margin = sec.right_margin = Cm(2.2); sec.top_margin = sec.bottom_margin = Cm(2.2)
st = doc.styles['Normal']; st.font.name = 'Times New Roman'; st.font.size = Pt(10.5)
st.element.rPr.rFonts.set(qn('w:eastAsia'), '宋体')

def p(text, bold=False, size=10.5):
    par = doc.add_paragraph(); par.paragraph_format.space_after = Pt(4)
    r = par.add_run(text); r.font.name = 'Times New Roman'; r.font.size = Pt(size); r.bold = bold
    r._element.get_or_add_rPr().rFonts.set(qn('w:eastAsia'), '宋体'); return par

def h(text):
    par = doc.add_paragraph(); par.paragraph_format.space_before = Pt(10); par.paragraph_format.space_after = Pt(3)
    r = par.add_run(text); r.font.name = 'Times New Roman'; r.font.size = Pt(12); r.bold = True
    r._element.get_or_add_rPr().rFonts.set(qn('w:eastAsia'), '宋体')

t = doc.add_paragraph(); t.alignment = WD_ALIGN_PARAGRAPH.CENTER
r = t.add_run('BMC Medical Informatics and Decision Making 投稿清单'); r.bold = True; r.font.size = Pt(14); r.font.name = 'Times New Roman'
r._element.get_or_add_rPr().rFonts.set(qn('w:eastAsia'), '宋体')
p('稿件：Zero-Shot Prediction of Cardiometabolic and Mental Health Outcomes from National Survey Profiles by Open-Source Large Language Models: A Benchmark Against Traditional Machine Learning on NHANES 2021–2023', size=9.5)
p('作者：Jinlu Yan，ORCID 0009-0002-5072-3509。整理日期 2026-12-25。', size=9.5)

h('1. 要上传的文件')
p('1) Cover_Letter.docx（已含 ORCID；数据声明为“可向通讯作者合理索取”）')
p('2) Manuscript_BMC_MIDM.docx：BMC 格式主稿，摘要 333 词，正文约 3,310 词，6 表，参考文献 19 条，图注 7 条（图片单独上传）')
p('3) Additional file 1：Supplementary_Materials.docx（表 S1–S15）')
p('4) Additional file 2：Figures 文件夹（7 幅，PDF + 300 dpi TIFF）')
p('5) Additional file 3：Scripts + Data 打包（ZIP）')
p('6) Title page 信息已在主稿首页：题目、作者、ORCID、单位、通讯作者邮箱')

h('2. 摘要与正文结构')
p('摘要：Background / Methods / Results / Conclusions 四段，333 词（BMC 上限 350 词）。')
p('正文：Background、Methods、Results、Discussion、Conclusions，无编号章节。')
p('BMC 研究论文不设字数上限；正文约 3,310 词。')

h('3. Declarations（主稿已含）')
p('Ethics approval and consent to participate：NHANES 方案经 NCHS 研究伦理审查委员会批准，公开去标识数据，本二次分析豁免额外伦理审查。')
p('Consent for publication：Not applicable.')
p('Availability of data and materials：NHANES 数据可从 CDC 获取；派生数据、测试集、逐例模型输出、校准样本输出与派生表可向通讯作者合理索取。')
p('Code availability：列出 Python/R 版本；脚本与提示词模板可向通讯作者合理索取。')
p('Competing interests：作者声明无竞争性利益。')
p('Funding：无专项资助。')
p('Authors\' contributions：闫锦路为唯一作者及通讯作者，提出研究问题、指导分析、审阅全部结果、撰写论文。')
p('Acknowledgements：Not applicable.')
p('Authors\' information：单位与 ORCID。')
p('AI use disclosure：DeepSeek 用于辅助分析设计、代码与文字起草；全部输出、数字与参考文献由作者核对。')

h('4. 提交前要在线核对的三项')
p('1) 期刊“Submission guidelines”页的摘要词数上限、图表数量上限与参考文献样式（BMC 站点本次访问返回 503，未能实时抓取，格式按 BMC 通用规范整理）。')
p('2) 文章类型是否选“Research article”，以及是否收“Benchmark/negative result”类稿件（该刊 2024–2026 年有 221 篇 LLM 相关论文，提示可收）。')
p('3) 数据可用性声明是否接受“可向作者索取”；若编辑要求公开，可改为“数据存于公开仓库”并附链接。')

h('5. 常见退稿点与本稿的对应')
p('缺少外部验证：已在局限中写明仅单次 300 人测试划分。')
p('模型只测两个：已加 Qwen3-8B 与 Llama-3.1-8B-Instruct 两个敏感性模型。')
p('目标泄漏：HbA1c、血压、PHQ-9 已从预测变量剔除，并做了加回 HbA1c 的敏感性分析。')
p('校准不独立：Platt 缩放在训练集抽取的独立 300 人校准集上拟合。')
p('报告规范：已附 TRIPOD+AI 与 TRIPOD-LLM 逐条对照表（表 S6、S7）。')
p('可复现性：脚本、派生数据、逐例输出齐全；GitHub 仓库存在但论文不写链接。')

doc.save(out)
print('saved', out)
