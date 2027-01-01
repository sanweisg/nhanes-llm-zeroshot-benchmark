# -*- coding: utf-8 -*-
"""Chinese manuscript v5 mirroring the restructured English v4 (3 tables, 4 figures)."""
import os
import pandas as pd
from docx import Document
from docx.shared import Pt, Cm
from docx.enum.text import WD_ALIGN_PARAGRAPH, WD_LINE_SPACING
from docx.enum.table import WD_TABLE_ALIGNMENT
from docx.oxml.ns import qn
from docx.oxml import OxmlElement

BASE = r"C:\Users\Administrator\Documents\deepseek-harness\default-workspace\nhanes_fairness"
PKG = r"C:\Users\Administrator\Desktop\LLM_NHANES_投稿包"
FIG = os.path.join(BASE, "figures_v5")
OUT = os.path.join(PKG, "中文稿_LLM零样本预测NHANES.docx")

ms = pd.read_csv(os.path.join(BASE, "v2_main_summary.csv"))
ci = pd.read_csv(os.path.join(BASE, "v2_auc_ci.csv"))
slope = pd.read_csv(os.path.join(BASE, "v2_calibration_slope.csv"))
dl = pd.read_csv(os.path.join(BASE, "v2_delong.csv"))
fs = pd.read_csv(os.path.join(BASE, "v2_fullsample_summary.csv"))
fsd = pd.read_csv(os.path.join(BASE, "v2_fullsample_delong.csv"))
brrd = pd.read_csv(os.path.join(BASE, "v2_fullsample_brr_diff.csv"))
fsm = pd.read_csv(os.path.join(BASE, "v3_fullsample_muse_summary.csv"))
fsmd = pd.read_csv(os.path.join(BASE, "v3_fullsample_muse_delong.csv"))
brrm = pd.read_csv(os.path.join(BASE, "v3_fullsample_muse_brr_diff.csv"))
exq = pd.read_csv(os.path.join(BASE, "external_2017_qwen_summary.csv")).set_index("outcome")
exm = pd.read_csv(os.path.join(BASE, "external_2017_muse_summary.csv")).set_index("outcome")
ext = pd.read_csv(os.path.join(BASE, "external_2017_traditional.csv"))
exd = pd.read_csv(os.path.join(BASE, "external_2017_delong.csv"))
exmd = pd.read_csv(os.path.join(BASE, "external_2017_muse_delong.csv"))
t1 = pd.read_csv(os.path.join(BASE, "table1_characteristics_v2.csv"))
O3 = ["HTN", "DIAB", "DEPR"]
CN = {"HTN": "高血压", "DIAB": "糖尿病", "DEPR": "抑郁"}


def pv(x):
    return "<0.001" if x < 0.001 else f"{x:.3f}"


def new_doc():
    d = Document(); sec = d.sections[0]
    sec.page_width, sec.page_height = Cm(21.0), Cm(29.7)
    sec.left_margin = sec.right_margin = Cm(2.0); sec.top_margin = sec.bottom_margin = Cm(2.0)
    st = d.styles['Normal']; st.font.name = 'Times New Roman'; st.font.size = Pt(11)
    st.element.rPr.rFonts.set(qn('w:eastAsia'), '宋体')
    st.paragraph_format.line_spacing_rule = WD_LINE_SPACING.ONE_POINT_FIVE
    st.paragraph_format.space_after = Pt(6)
    return d


def sr(r, size=11, bold=False, italic=False):
    r.font.name = 'Times New Roman'; r._element.rPr.rFonts.set(qn('w:eastAsia'), '宋体')
    r.font.size = Pt(size); r.bold = bold; r.italic = italic; return r


def para(d, text, size=11, bold=False, italic=False, indent=True):
    p = d.add_paragraph()
    if indent: p.paragraph_format.first_line_indent = Cm(0.74)
    p.paragraph_format.space_after = Pt(6)
    sr(p.add_run(text), size, bold, italic); return p


def h1(d, text):
    p = d.add_paragraph(); p.paragraph_format.space_before = Pt(12); p.paragraph_format.space_after = Pt(4)
    sr(p.add_run(text), 12, True); return p


def h2(d, text):
    p = d.add_paragraph(); p.paragraph_format.space_before = Pt(8); p.paragraph_format.space_after = Pt(3)
    sr(p.add_run(text), 11, True); return p


def borders(cell, top=None, bottom=None):
    tcPr = cell._tc.get_or_add_tcPr(); b = tcPr.find(qn('w:tcBorders'))
    if b is None:
        b = OxmlElement('w:tcBorders'); tcPr.append(b)
    for edge, sz in (("top", top), ("bottom", bottom)):
        if sz is not None:
            e = OxmlElement(f'w:{edge}'); e.set(qn('w:val'), 'single'); e.set(qn('w:sz'), str(sz))
            e.set(qn('w:space'), '0'); e.set(qn('w:color'), '000000'); b.append(e)


def table(d, df, caption, note=None, fs_=7.6):
    cp = d.add_paragraph(); cp.paragraph_format.space_before = Pt(8); cp.paragraph_format.space_after = Pt(3)
    sr(cp.add_run(caption), 9.5, True)
    t = d.add_table(rows=len(df) + 1, cols=len(df.columns)); t.alignment = WD_TABLE_ALIGNMENT.CENTER
    for j, c in enumerate(df.columns):
        cell = t.cell(0, j); cell.text = ''; p = cell.paragraphs[0]; p.alignment = WD_ALIGN_PARAGRAPH.CENTER
        sr(p.add_run(str(c)), fs_, True)
    for i, (_, row) in enumerate(df.iterrows()):
        for j, v in enumerate(row):
            cell = t.cell(i + 1, j); cell.text = ''; p = cell.paragraphs[0]
            p.alignment = WD_ALIGN_PARAGRAPH.LEFT if j == 0 else WD_ALIGN_PARAGRAPH.CENTER
            sr(p.add_run(str(v)), fs_)
    for j in range(len(df.columns)):
        borders(t.cell(0, j), top=12, bottom=6); borders(t.cell(len(df), j), bottom=12)
    if note:
        np_ = d.add_paragraph(); np_.paragraph_format.space_before = Pt(2)
        sr(np_.add_run(note), 8.0, italic=True)


def figure(d, path, caption, w=15.5):
    p = d.add_paragraph(); p.alignment = WD_ALIGN_PARAGRAPH.CENTER
    p.add_run().add_picture(path, width=Cm(w))
    cp = d.add_paragraph(); cp.paragraph_format.space_after = Pt(8); sr(cp.add_run(caption), 9.0)


d = new_doc()
p = d.add_paragraph(); p.alignment = WD_ALIGN_PARAGRAPH.CENTER
sr(p.add_run("零样本开源权重语言模型从调查数据预测慢性病的判别与校准：基于 NHANES 2021–2023 的训练模型对照基准"), 14, True)
p = d.add_paragraph(); p.alignment = WD_ALIGN_PARAGRAPH.CENTER; sr(p.add_run("闫锦路"), 11.5, True)
p = d.add_paragraph(); p.alignment = WD_ALIGN_PARAGRAPH.CENTER; sr(p.add_run("华北理工大学公共卫生学院，河北唐山"), 10)
p = d.add_paragraph(); p.alignment = WD_ALIGN_PARAGRAPH.CENTER; sr(p.add_run("ORCID: 0009-0002-5072-3509；通讯作者：jinlu@stu.ncst.edu.cn"), 10)

h1(d, '摘要')
para(d, '背景：大语言模型可以把一行调查数据写成文本，不做任务训练就给出预测。这类预测与在同一批变量上训练的模型相比如何，其概率能否当作风险读，尚不清楚。', 10.5)
para(d, '方法：分析 NHANES 2021–2023 成年人，结局为高血压、糖尿病、抑郁，用 8 个不含结局成分的特征。训练 logistic 回归、随机森林、XGBoost、LightGBM；Qwen4-35B-A3B 回答三种零样本提示，Muse-Glimmer-1.5-30B 回答一种，用 Yes/No token 概率评分。主比较用全样本（4,963、5,005、4,440 人）的加权 AUC 与 DeLong 检验；300 人测试集用于提示词、校准与阈值分析；NHANES 2017–2018 做外部验证；学习曲线比较零样本 LLM 与用 50–2,000 名标注者训练的 logistic 回归。', 10.5)
para(d, '结果：全样本上 Qwen4 的 AUC 为 0.737、0.737、0.657，Muse 为 0.699、0.690、0.637，logistic 回归为 0.767、0.792、0.701（Qwen4 差值 0.030、0.055、0.044，p 均 <0.001），加权 AUC 排序相同。测试集上 Qwen4 为 0.748、0.771、0.664（与 logistic 回归的差 p = 0.160、0.299、0.006），2017–2018 为 0.750、0.653、0.646，logistic 回归为 0.801、0.740、0.712。Qwen4 判阳率为 64.0%、25.0%、20.3%，实测为 55.0%、16.3%、12.7%；Platt 校准把 Brier 分数从 0.261、0.175、0.198 降到 0.207、0.118、0.107，AUC 不变。用 300 名标注者训练的 logistic 回归与零样本 Qwen4 持平。', 10.5)
para(d, '结论：零样本 LLM 在 300 人测试集、全样本与外部周期上的排序能力都略低于训练模型；原始概率偏高。校准修好了概率水平，没修好排序；个体预测仍应以训练模型为默认。', 10.5)
para(d, '关键词：大语言模型；零样本预测；NHANES；校准；临床预测模型；基准评测', 10.5, italic=True, indent=False)

h1(d, '1 引言')
para(d, '大语言模型（LLM）读完一段简短档案就能给出预测，不需要任务训练[1,2]。这种零样本用法已被提议用于从结构化记录做临床预测[2–4]，也有多项研究把 LLM 与在同一批表格数据上训练的模型相比[1,5,6]。结果并不一致：有的报告在小表上 LLM 接近甚至超过训练模型[1]，有的报告低于同数据训练的模型[5,6]；仅提示词措辞就能明显改变判阳率[7]。')
para(d, '这些比较有三处直接影响能否落地，也使结果难读。多数用临床队列或基准表，而非全国概率抽样调查，分析不加权，结局定义也各不相同。LLM 的答案常被当作 yes/no 字符串评分，排序好但答在不利阈值上的模型显得更差；token 概率能给出连续评分，也才能单独看校准。很少有研究报告，训练模型需要多少名标注者才能追平零样本 LLM。报告遵循 TRIPOD+AI[8] 与 TRIPOD-LLM[9]。')
para(d, 'NHANES 是合适的检验场景：全国分层多阶段概率样本[10]，结局由测量和短问卷定义，8 个变量可以写成一份简短档案。全国调查数据的机器学习分析很多[11–15]，该文献也强调抽样权重与设计变量对估计的影响[16,17]。本文因此检验：通用 LLM 能否零样本预测个体调查结局，其分数是否像风险。')
para(d, '本文在 NHANES 2021–2023 上，用 8 个不含结局成分的特征，比较两个开源权重 LLM（Qwen4-35B-A3B、Muse-Glimmer-1.5-30B）与四个训练模型对高血压、糖尿病、抑郁的预测。主比较用全样本并加权；300 人测试集承担提示词、校准与阈值分析；NHANES 2017–2018 做外部验证；另用 50–2,000 名标注者训练 logistic 回归作比较。')

h1(d, '2 方法')
h2(d, '2.1 数据与结局')
para(d, '使用 NHANES 2021–2023 周期[10]（DEMO_L、BPXO_L、BMX_L、GHB_L、DIQ_L、DPQ_L、BPQ_L、SMQ_L），为美国非机构化人群的分层多阶段概率样本。限 20 岁及以上成人；273 名 18–19 岁者无教育值，排除。加权用检查权重 WTMEC2YR。')
para(d, '三个二分类结局事先定义。高血压：可用振荡法读数中收缩压均值 ≥130 mmHg 或舒张压均值 ≥80 mmHg，或当前服用降压药（BPQ150 = 1）。糖尿病：HbA1c ≥6.5% 或自报诊断（DIQ010 = 1）。抑郁：PHQ-9 总分 ≥10；9 个条目全部作答才计分，任一缺失按缺失处理。BPQ150 或 BPQ050A 缺失记为未服药，HbA1c 缺失记为无实验室证据，DIQ010 = 3 记为无自报诊断。')
para(d, '8 个特征为年龄、性别、种族/族裔（5 类）、教育（5 类）、家庭收入贫困比、体质指数、腰围、当前吸烟。当前吸烟定义为一生吸烟 ≥100 支（SMQ020 = 1）且现在每天或偶尔吸烟（SMQ040 = 1 或 2），其余记为非当前吸烟。HbA1c 不作为预测变量，因为它是糖尿病定义的一部分；血压、降压药、PHQ-9 条目同样排除，预测变量中不含结局成分。8 个特征或结局缺失者从该结局分析中排除（表 1）。')

h2(d, '2.2 数据划分与训练模型')
para(d, '每个结局从分析样本中按结局分层随机抽 300 人为测试集（seed 42），其余为训练集。同一 8 个特征训练四个模型：logistic 回归（数值变量标准化、分类变量独热编码）、随机森林（300 棵树、最大深度 8、最小叶节点 20）、XGBoost 与 LightGBM（300 棵树、最大深度 4、学习率 0.05、行与列子采样 0.8）。类别不平衡未重采样。另设全判阴性分类器与两条确定性糖尿病规则（HbA1c ≥6.5%；HbA1c ≥6.5% 或自报）作参照。测试集全部指标见表 S22。')

h2(d, '2.3 大语言模型与评分')
para(d, '两个 LLM 用 llama.cpp（build b13435，上下文 4096 token）在单张显卡（NVIDIA GeForce RTX 4080 Laptop，12 GB）运行。Qwen4-35B-A3B 每次约 0.9 秒，Muse-Glimmer-1.5-30B 约 27 秒。Muse-30B 另在租用的 NVIDIA RTX 5090（32 GB）上以同一 build 与采样设置运行，用于全样本与测试集的一次重跑。Qwen4-35B-A3B（UD-IQ4_XS）关闭思考，温度 0，最多输出 4 个 token。Muse-Glimmer-1.5-30B（UD-Q3_K_XL）推理强度设为低，温度 0，最多 600 个 token；1 条截断回答改在 900 token 重跑。解析前先规范 Markdown 格式：Qwen4 以第一个词为 Yes 判阳；Muse 取最后一个 Yes 或 No token。服务端在 Yes/No 答案 token 处返回 Qwen4 的 top-10、Muse 的 top-20 候选 token 对数概率。2,700 条测试回答中有 1,100 条被 Markdown 星号包裹，其 Yes/No 概率重跑一次读取；520 条少样本测试回答中有 68 条重跑给出相反答案，这 68 条各最多重问 16 次，没有一次回到首轮答案，最终采用第一次重跑的答案。得分按 exp(log p_Yes) / [exp(log p_Yes) + exp(log p_No)] 计算。')
para(d, '每份档案写成 8 行文本。Qwen4 用三种提示：基础提示（问是否患病，要求回答一个词）；定义提示（加入结局判定标准）；少样本提示（从训练集抽 4 份带标签档案，2 阳 2 阴，seed 42）。Muse 用基础提示。提示原文见补充材料。')

h2(d, '2.4 指标与统计分析')
para(d, '报告 AUC、加权 AUC（WTMEC2YR）、Brier 分数与判阳率（LLM 用自己的 Yes/No 答案，训练模型用预测概率 ≥0.5）。AUC 与 Brier 用连续分数；准确率、平衡准确率、灵敏度、特异度、MCC 用二分类答案。测试集 AUC 的 95% CI 用 2,000 次 bootstrap；logistic 回归与各 LLM、两个 LLM 之间的 AUC 差用同一批重抽样与 DeLong 检验。P 值为描述性，未做多重比较校正；三个结局为事先设定。')
para(d, 'Qwen4 基础提示得分的校准用 Platt 校准，参数在训练集内另抽的 300 人校准集（seed 43，按结局分层）上拟合，原样用于测试集。该样本与测试集不重叠，只用于估计 Platt 参数；单调变换，AUC 不变。校准截距、斜率与 calibration-in-the-large 用结局对预测概率 logit 回归估计。Youden 阈值在训练集（训练模型）或校准集（Qwen4）上选。报告清单见表 S6、S7。分析用 Python 3.12（pandas 2.3、scikit-learn 1.9、XGBoost 3.4、LightGBM 4.7）与 R 4.6.1（ggplot2 4.0.3）。')

h2(d, '2.5 外部验证')
para(d, 'NHANES 2017–2018（J 周期；DEMO_J、BPX_J、BMX_J、GHB_J、DIQ_J、DPQ_J、BPQ_J、SMQ_J）作外部验证样本。结局与特征定义同 2.1，仅两处因周期不同：血压用听诊法读数（BPX_J，最多 3 次读数均值），降压药为 BPQ050A = 1。每个结局按结局分层随机抽 300 人（seed 42）。2021–2023 训练集拟合的模型原样应用，Qwen4-35B 与 Muse-30B 用基础提示零样本作答，均不在 2017–2018 上重拟合。AUC 的 95% CI 用 2,000 次 bootstrap，AUC 差用 DeLong 检验。')

h2(d, '2.6 全样本评估与学习曲线')
para(d, '主比较用全分析样本。Qwen4-35B 与 Muse-30B 各自对全部个体回答基础提示（4,963、5,005、4,440；每个模型 14,408 次调用），训练模型用五折折外预测在同一批人上评估。配对 AUC 差用 DeLong 检验。加权 AUC 用 WTMEC2YR，加权 AUC 及配对差的 95% CI 用平衡重复复制（64 次重复，Fay 0.5，层 SDMVSTRA，PSU SDMVPSU）。')
para(d, '为回答零样本 LLM 替代多少标注数据，在 2021–2023 训练集内随机抽 n = 50、100、200、300、500、1,000、2,000 名标注者训练 logistic 回归（每档 20 次，按结局分层，预处理同 2.2），在同一 300 人测试集评估；图中给出 Qwen4 与全样本 logistic 的 AUC 作参照。')

h2(d, '2.7 敏感性分析')
para(d, '把 HbA1c 加回糖尿病预测变量，在 292 名有 HbA1c 的测试对象上重做，所有模型重拟合或重新提问。全糖尿病样本中，HbA1c 缺失且无自报诊断者（181 人）另做一次排除分析：四个训练模型在剩余训练集上重拟合，Qwen4 与 Muse 的答案沿用，全样本（n = 4,824，五折折外预测）与剩余 292 名测试对象各算一遍。少样本稳定性另用两组示例（seed 101、202）；两个 8B 模型与 20 次随机划分见表 S10、S17。决策曲线与亚组在补充材料。')

h1(d, '3 结果')
h2(d, '3.1 样本特征')
para(d, '分析样本为高血压 4,963 人、糖尿病 5,005 人、抑郁 4,440 人。加权平均年龄约 49 岁，女性约 51%，非西班牙裔白人 62–65%。加权当前吸烟率 14.8–15.0%。加权患病率为高血压 49.1%、糖尿病 13.2%、抑郁 12.1%；未加权为 55.0%、16.2%、12.5%（表 1）。测试集阳性数分别为 165、49、38 人。')

h2(d, '3.2 全分析样本上的判别')
para(d, '表 3 与图 1B 给出主比较。全分析样本上，Qwen4 的 AUC 为高血压 0.737（95% CI 0.723–0.750）、糖尿病 0.737（0.719–0.755）、抑郁 0.657（0.633–0.682），Muse 为 0.699（0.684–0.713）、0.690（0.669–0.712）、0.637（0.611–0.663），logistic 回归为 0.767（0.755–0.780）、0.792（0.776–0.807）、0.701（0.679–0.724），其余训练模型为 0.749–0.761、0.781–0.791、0.663–0.698。Qwen4 三个结局都低于 logistic 回归（差值 0.030、0.055、0.044；DeLong p 均 <0.001）。加权 AUC 排序相同（Qwen4 为 0.747、0.764、0.639，logistic 回归为 0.780、0.812、0.681），配对差为 −0.034（95% CI −0.044 至 −0.023）、−0.048（−0.063 至 −0.032）、−0.042（−0.064 至 −0.020），来自平衡重复复制。Muse 也低于 logistic 回归（各结局 DeLong p < 0.001）；其加权 AUC 为 0.715、0.699、0.631，与 logistic 回归的加权配对差为 −0.065（−0.080 至 −0.050）、−0.113（−0.131 至 −0.094）、−0.051（−0.103 至 0.001）。')
para(d, 'Qwen4 在全样本上的判阳率为 61.4%、25.8%、16.7%，Muse 为 69.5%、36.9%、22.6%，实测为 55.0%、16.2%、12.5%；Brier 分数为 0.263、0.206、0.173（Qwen4）与 0.300、0.311、0.239（Muse），logistic 回归为 0.193、0.117、0.104。二分类答案的平衡准确率 Qwen4 为 0.681、0.639、0.595，logistic 回归为 0.702、0.552、0.505；训练模型的判阳率为 60.6%、4.0%、0.3%。')

h2(d, '3.3 测试集评估与提示词敏感性')
para(d, '在 300 人测试集上（表 2、图 1A），Qwen4 基础提示的 AUC 为 0.748、0.771、0.664，Muse 为 0.668、0.747、0.676。与 logistic 回归的 AUC 差在高血压为 0.024（95% CI −0.011–0.059；p = 0.160），糖尿病为 0.028（−0.025–0.081；p = 0.299），均含 0；抑郁为 0.085（0.029–0.146；p = 0.006）。Qwen4 在高血压高于 Muse（0.079，0.023–0.134；p = 0.003）；糖尿病为 0.024（−0.046–0.093），抑郁为 −0.012（−0.088–0.065）。这是检验效能问题，不是模式不同（见 3.2）。')
para(d, '提示词措辞对判阳率的影响远大于对 AUC 的影响（图 3；表 S1）。高血压 AUC 在基础、定义、少样本提示下为 0.748、0.749、0.754；糖尿病为 0.771、0.779、0.735；抑郁为 0.664、0.700、0.741。定义提示把高血压判阳率抬到 86.0%、抑郁抬到 50.3%，实测为 55.0% 与 12.7%；少样本提示为 61.7% 与 29.3%。糖尿病定义提示把判阳率从 25.0% 抬到 40.7%，少样本提示到 52.7%。没有任何提示形式让 Qwen4 在三个结局上都超过 logistic 回归。')

h2(d, '3.4 NHANES 2017–2018 外部验证')
para(d, '2017–2018 测试集阳性数为 168、57、26 人（表 3、图 1C）。logistic 回归的 AUC 为 0.801、0.740、0.712，其余训练模型为 0.663–0.792。Qwen4 为 0.750（95% CI 0.693–0.804）、0.653（0.578–0.726）、0.646（0.527–0.763），对 logistic 回归的 DeLong p 为 0.004、<0.001、0.159。其判阳率为 61.3%、28.0%、20.3%，实测为 56.0%、19.0%、8.7%，Brier 分数为 0.270、0.267、0.176。Muse-30B 为 0.656（0.594–0.720）、0.660（0.578–0.741）、0.525（0.398–0.656），对 logistic 回归 p 为 <0.001、0.017、0.004，对 Qwen4 p 为 <0.001、0.804、0.035。2017–2018 高血压测试集中 3 名血压正常者自报既往诊断（BPQ020 = 1）但 BPQ050A 缺失；排除后 AUC 变化为 logistic 0.003、Qwen4 0.004、Muse 0.001。')

h2(d, '3.5 Qwen4 得分的校准')
para(d, 'Qwen4 对三个结局都高估阳性（图 2、表 2）。平均预测概率为 0.615、0.255、0.217，实测为 0.550、0.163、0.127；Brier 分数为 0.261、0.175、0.198，logistic 回归为 0.192、0.114、0.101。原始 Qwen4 得分的校准斜率为 0.197、0.260、0.149，logistic 回归为 0.984、1.015、1.230，calibration-in-the-large 为 −1.047、−1.608、−2.039（表 S12）。在独立 300 人校准集上拟合的 Platt 校准把 Brier 分数降到 0.207、0.118、0.107，平均预测概率移到 0.561、0.158、0.133，校准斜率为 1.035、1.214、1.003；AUC 不变（0.748、0.771、0.664）。')
para(d, '两项检查把校准扩展到测试集之外。全分析样本上，原始 Qwen4 得分的校准斜率为 0.188、0.198、0.144，calibration-in-the-large 为 0.000、−1.250、−1.523，Brier 分数为 0.263、0.206、0.173；五折交叉拟合的 Platt 校准把 Brier 分数降到 0.204、0.124、0.106（表 S25）。把 2021–2023 的校准参数原样用于 2017–2018 外部样本，Brier 分数由高血压 0.270 降到 0.202、糖尿病 0.267 降到 0.154、抑郁 0.176 降到 0.080，校准斜率由 0.186、0.119、0.144 升到 0.909、0.491、0.816（表 S26）。')
para(d, '决策曲线在补充材料（图 S3、表 S15）。')

h2(d, '3.6 零样本 Qwen4 替代多少名标注者')
para(d, '图 4 为 300 人测试集上的学习曲线。logistic 回归用 300 名标注者时 AUC 为 0.758、0.772、0.693，500 名时为 0.764、0.787、0.711，全训练集为 0.772、0.799、0.749；零样本 Qwen4 为 0.748、0.771、0.664。约 300 名标注者时 logistic 回归已与零样本 LLM 持平或更高：高血压 0.758 对 0.748，糖尿病 0.772 对 0.771，抑郁高 0.03（0.693 对 0.664）。100 名标注者时 logistic 回归在高血压（0.722）与抑郁（0.643）低于 Qwen4，糖尿病接近（0.749）。')

h2(d, '3.7 敏感性与亚组分析')
para(d, '把 HbA1c 加回糖尿病预测变量（292 名有 HbA1c 的测试对象），AUC 由 Qwen4 0.772 升到 0.941，Muse 由 0.746 升到 0.813，logistic 回归由 0.799 升到 0.952，模型排序不变；可作为结局泄漏的阳性对照（表 S8）。三组随机少样本示例下平均 AUC 为 0.738（SD 0.015）、0.764（0.026）、0.702（0.039），三组答案完全一致的比例为 77.7%、78.3%、58.0%（表 S9）。两个 8B 模型与 20 次随机划分见表 S10、S17。排除这 181 人后剩 4,824 人（812 例阳性），四个训练模型同时去掉这 181 人重拟合。Qwen4 AUC 为 0.738，logistic 回归为 0.793（加权 0.766 与 0.812；加权配对差 −0.046，95% CI −0.062 至 −0.031）；剩余 292 名测试对象上 logistic 回归 0.800、Qwen4 0.772（DeLong p = 0.285）。模型排序不变（表 S27、S28）。')
para(d, '亚组分析为描述性，见补充材料（图 S2、表 S13）。性别间平衡准确率差异较小（0.544–0.728）；高血压上 Qwen4 在高中及以下（0.545–0.609）低于大专及以上（0.695），Muse 排序相同。')

h1(d, '4 讨论')
para(d, '在三个 NHANES 结局上，两个开源权重 LLM 的零样本预测在 300 人测试集与外部周期上都没有追平在同一 8 个变量上训练的模型；全样本上两者都低于 logistic 回归，Qwen4 低 0.03–0.06 AUC，Muse 低 0.05–0.11，加权 AUC 排序相同。300 人测试集上 Qwen4 与 logistic 回归的差只有抑郁显著，说明 300 人测试集很难分开全样本差 0.03 的两个模型。2017–2018 外部验证在高血压与糖尿病上重复了该排序；Muse-30B 三个结局都低于 logistic 回归，只有高血压显著。')
para(d, '这与近期最大规模的比较一致：多中心电子病历研究中，本地训练的模型在临床预测任务上优于 LLM[6]。本刊 2026 年有一项研究给出相反结果：在 21,049 条手术记录上，带少样本示例和模型生成特征的大语言模型做 ASA 分级准确率 66%，LightGBM 为 54%[18]。该研究用的是 ASA 分级这一不同标签、手术数据库，且是少样本提示，与本文比较的不是同一个问题。相反的说法（零样本 LLM 可超过充分训练的基线）来自训练集小、特征多的场景[1]；本文训练集有 4,000–4,700 人、8 个特征。')
para(d, 'LLM 得分不经重新校准不能当概率用。校准斜率 0.15–0.26 意味着预测概率 0.8 在 logit 尺度上大致只对应 0.6；平均预测概率为 0.615、0.255、0.217，实测为 0.550、0.163、0.127。在独立 300 人校准集上做 Platt 校准后，水平与斜率被修正（斜率 1.00–1.21），Brier 分数降 0.05–0.09，AUC 不变。决策曲线显示收益：原始 Qwen4 在糖尿病与抑郁多数阈值跌破不治疗线，校准后高血压与糖尿病落在与 logistic 回归相同的决策区间，抑郁仍无获益。几百名标注者的校准集是把 LLM 得分当风险用的前提，不是可选项[8]。')
para(d, '提示词措辞是第二个不稳定来源。定义提示把高血压判阳率从 64.0% 抬到 86.0%，抑郁从 20.3% 抬到 50.3%，AUC 只变 0.001 与 0.036。少样本示例使判阳率最多变动 32 个百分点；抑郁在三组示例下有 42.0% 的受访者答案不同。报告提示原文与判阳率，应成为该领域的最低要求[7]。')
para(d, '学习曲线回答“替代多少标注数据”。约 300 名标注者时，同一 8 个特征的 logistic 回归在高血压、糖尿病上与零样本 Qwen4 持平，抑郁高 0.03；100 名标注者时 LLM 在高血压、抑郁上仍有竞争力。手上有几百个带结局样本、特征又不多的人，没有理由优先选 LLM；标注不足 100 的人可以选，但要把得分重新校准。')
para(d, '局限。提示词、校准与阈值分析各结局只用一个 300 人测试集；全样本比较避免了判别力上的这一问题，五折交叉拟合校准也重现了低斜率（0.19、0.20、0.14），但用于外部样本的校准参数仍来自每结局 300 人。只考察两个大型开源权重 LLM、两个 8B 模型与零样本提示；微调、检索与更大的闭源模型可能不同。8 个特征是为写成短文本并避开结局成分而选，未测试更丰富档案。HbA1c 分析限于 292 名测试对象，未在 2017–2018 重复；8B 模型只用基础提示；Muse 全样本答案来自另一台 GPU 上的第二次运行；重叠的 300 名测试对象中，它与表 2 所用笔记本答案一致 844/900，重跑 900 条测试调用一致 93.7%，AUC 变动 0.018、−0.071、0.005（表 S29），单次运行的 LLM AUC 带运行噪声。两个 LLM 的训练数据截止时间未公布，不能排除预训练见过 NHANES 2021–2023；若有，只会对 LLM 有利。DeLong 检验与 bootstrap 把测试集当作简单随机样本，测试集加权 AUC 用 WTMEC2YR 但未做设计基础方差；平衡重复复制只用于全样本。NHANES 为横断面调查，本文不做因果推断。')

h1(d, '5 结论')
para(d, '开源权重 LLM 的零样本预测在 300 人测试集与外部周期上都略逊于在同一 8 个调查变量上训练的 logistic 回归，全样本上两者也都略低（Muse 抑郁的加权差含 0）；原始概率偏高。几百名标注者上的 Platt 校准能修正 Brier 分数与校准斜率，修正不了排序；约 300 名标注者训练的 logistic 回归已与零样本 LLM 持平。从结构化调查数据做个体预测，训练模型仍是默认；LLM 得分要有标注校准样本才能当概率读。')

h1(d, '声明')
for t in [
    '伦理批准：NHANES 方案经美国国家卫生统计中心研究伦理审查委员会批准；数据公开且去标识化。本文不接触受试者，也不使用可识别个人身份的信息。按《涉及人的生命科学和医学研究伦理审查办法》（2023）第三十二条，使用合法获得的公开数据或匿名化数据，不对人体造成伤害、不涉及敏感个人信息或商业利益的，可以免除伦理审查；本研究符合上述条件，因此免于伦理审查，无需华北理工大学医学伦理审查委员会批准。',
    '知情同意：不适用；使用公开去标识化数据。',
    '发表同意：不适用。',
    '数据可用性：NHANES 2021–2023 与 2017–2018 数据可从美国国家卫生统计中心获取（https://wwwn.cdc.gov/nchs/nhanes/）。分析代码见 https://github.com/sanweisg/nhanes-llm-zeroshot-benchmark。派生分析数据、测试集、逐人模型输出、校准集输出与派生表可向通讯作者合理索取，同一仓库中也有。',
    '代码可用性：Python 3.12（pandas 2.3、scikit-learn 1.9、XGBoost 3.4、LightGBM 4.7）；R 4.6.1（ggplot2 4.0.3）。分析脚本与提示模板见上述仓库，也可向通讯作者索取。',
    '方案与注册：本研究未另拟方案，未注册。',
    '基金：本研究未获任何公共、商业或非营利机构的专项资助。',
    '致谢：不适用。',
    '利益冲突：作者声明无竞争性利益。',
    '作者贡献：闫锦路为唯一作者与通讯作者，提出研究问题、监督分析、核查全部结果并撰写稿件。',
    'AI 使用声明：分析类与生成类任务均使用了 AI 工具。DeepSeek（经 DeepSeek Harness 桌面客户端访问，2025 年 12 月至 2026 年 12 月）用于协助设计分析、编写分析与绘图代码、起草与修改稿件；代表性提示包括请其编写模型拟合与评估代码、改写方法学与讨论段落、对照结果文件核查数字。另用其他大语言模型检查稿件与代码的错误。全部输出、数字与引文均由作者对照源文件核查，作者对发表内容负全部责任。',
]:
    para(d, t, indent=False)

h1(d, '参考文献')
refs = [
 'Grushina D, Kuvshinova K, Kostromina A, et al. Do you even need more data? Rethinking LLM deployment for label-scarce tabular classification with TabLens. arXiv:2605.24417 (2026).',
 'Jiang LY, Liu XC, Nejatian NP, et al. Health system-scale language models are all-purpose prediction engines. Nature, 2023, 619: 357–362.',
 'Hager P, Jungmann F, Holland R, et al. Evaluation and mitigation of the limitations of large language models in clinical decision-making. Nat Med, 2024, 30: 2613–2622.',
 'Wornow M, Xu Y, Thapa R, et al. The shaky foundations of large language models and foundation models for electronic health records. npj Digit Med, 2023, 6: 135.',
 'Ghaffarzadeh-Esfahani M, et al. Large language models versus classical machine learning performance in COVID-19 mortality prediction using high-dimensional tabular data. Sci Rep, 2025, 15: 42712.',
 'Brown KE, Yan C, Li Z, et al. Large language models are less effective at clinical prediction tasks than locally trained machine learning models. J Am Med Inform Assoc, 2025, 32(5): 811–822.',
 'Kuo JR, Chen GY, Yap XHV, et al. Prompt-sensitive decision behavior of large language models in intensive care unit mortality prediction for spontaneous intracerebral hemorrhage: comparative benchmarking study. J Med Internet Res, 2026, 28: e29701.',
 'Collins GS, Moons KGM, Dhiman P, et al. TRIPOD+AI statement. BMJ, 2024, 385: e078378.',
 'Gallifant J, Afshar M, Ameen S, et al. The TRIPOD-LLM reporting guideline. Nat Med, 2025, 31: 60–69.',
 'National Center for Health Statistics. National Health and Nutrition Examination Survey, 2021–2023. https://wwwn.cdc.gov/nchs/nhanes/',
 'Lundberg SM, Lee SI. A unified approach to interpreting model predictions. Adv Neural Inf Process Syst, 2017, 30: 4765–4774.',
 'Lundberg SM, Erion G, Chen H, et al. From local explanations to global understanding with explainable AI for trees. Nat Mach Intell, 2020, 2: 56–67.',
 'Kim S, Park S, Ryu Y. Survey-weighted explainable gradient boosting for regional disparities in PHQ-9-defined depression in Korea: 2024 Korea Community Health Survey. Asian Nurs Res, 2026, 20(5): 493–503. doi:10.1016/j.anr.2026.10.004',
 'He Y, Ge H. Service-access factors add predictive information for lifetime HIV testing among United States adults: a survey-weighted explainable machine-learning study. Front Public Health, 2026, 14: 1954519.',
 'Li S, He J, Li F, et al. Who is more likely to receive up-to-date lung cancer screening? Frontiers in Public Health, 2026, 14: 1803742.',
 'MacNell N, Feinstein L, Wilkerson J, et al. Implementing machine learning methods with complex survey data. PLOS ONE, 2023, 18(1): e0280387.',
 'Dagdoug M, Haziza D. Machine learning methods for finite-population parameter estimation in survey sampling. Annu Rev Stat Appl, 2026.',
 'Ko SY, Huang TY, Huang MS, et al. Comparative analysis of large language models and machine learning for ASA classification using structured electronic health record data. J Med Syst, 2026, 50: 66.',
]
for i, r in enumerate(refs, 1):
    para(d, f'[{i}] {r}', 9.5, indent=False)

d.add_page_break()
h1(d, '表')
T1 = pd.DataFrame([
    ['年龄，岁', f"{t1.age[0]:.1f}", f"{t1.age[1]:.1f}", f"{t1.age[2]:.1f}"],
    ['女性，%', f"{t1.female[0]:.1f}", f"{t1.female[1]:.1f}", f"{t1.female[2]:.1f}"],
    ['非西班牙裔白人，%', f"{t1.nhw[0]:.1f}", f"{t1.nhw[1]:.1f}", f"{t1.nhw[2]:.1f}"],
    ['非西班牙裔黑人，%', f"{t1.nhb[0]:.1f}", f"{t1.nhb[1]:.1f}", f"{t1.nhb[2]:.1f}"],
    ['墨西哥裔美国人，%', f"{t1.mexam[0]:.1f}", f"{t1.mexam[1]:.1f}", f"{t1.mexam[2]:.1f}"],
    ['其他种族/族裔，%', f"{t1.other[0]:.1f}", f"{t1.other[1]:.1f}", f"{t1.other[2]:.1f}"],
    ['大专及以上，%', f"{t1.college[0]:.1f}", f"{t1.college[1]:.1f}", f"{t1.college[2]:.1f}"],
    ['家庭收入贫困比', f"{t1.pir[0]:.1f}", f"{t1.pir[1]:.1f}", f"{t1.pir[2]:.1f}"],
    ['体质指数，kg/m²', f"{t1.bmi[0]:.1f}", f"{t1.bmi[1]:.1f}", f"{t1.bmi[2]:.1f}"],
    ['腰围，cm', f"{t1.waist[0]:.1f}", f"{t1.waist[1]:.1f}", f"{t1.waist[2]:.1f}"],
    ['当前吸烟，%', f"{t1.smoke[0]:.1f}", f"{t1.smoke[1]:.1f}", f"{t1.smoke[2]:.1f}"],
    ['加权患病率，%', f"{t1.prev_w[0]:.1f}", f"{t1.prev_w[1]:.1f}", f"{t1.prev_w[2]:.1f}"],
    ['未加权患病率，%', f"{t1.prev_unw[0]:.1f}", f"{t1.prev_unw[1]:.1f}", f"{t1.prev_unw[2]:.1f}"],
    ['分析样本，n', str(int(t1.n[0])), str(int(t1.n[1])), str(int(t1.n[2]))],
], columns=['特征', '高血压', '糖尿病', '抑郁'])
table(d, T1, '表 1. NHANES 2021–2023 分析样本的加权特征。', '注：数值为加权均值或百分比（WTMEC2YR）。8 个特征或结局缺失者已排除。', fs_=8.4)

rows = []
for o in O3:
    for label, mname in [('logistic 回归', 'Logistic'), ('随机森林', 'Random forest'), ('XGBoost', 'XGBoost'), ('LightGBM', 'LightGBM'), ('Qwen4-35B（基础）', 'Qwen4-35B (basic)'), ('Muse-30B', 'Muse-30B (reasoning)')]:
        r = ms[(ms.outcome == o) & (ms.model == mname)].iloc[0]
        c = ci[ci.outcome == o].iloc[0]
        if label.startswith('logistic'):
            auc = f"{c.logistic:.3f} ({c.logistic_lo:.3f}–{c.logistic_hi:.3f})"; dd = '参照'; pp = '—'
        elif label.startswith('Qwen4'):
            auc = f"{c.qwen:.3f} ({c.qwen_lo:.3f}–{c.qwen_hi:.3f})"; dd = f"{c.log_minus_qwen:.3f} ({c.lq_lo:.3f}–{c.lq_hi:.3f})"
            pp = pv(dl[(dl.outcome == o) & (dl.comparison == 'Logistic vs Qwen4')].iloc[0].p)
        elif label.startswith('Muse'):
            auc = f"{c.muse:.3f} ({c.muse_lo:.3f}–{c.muse_hi:.3f})"; dd = f"{c.log_minus_muse:.3f} ({c.lm_lo:.3f}–{c.lm_hi:.3f})"
            pp = pv(dl[(dl.outcome == o) & (dl.comparison == 'Logistic vs Muse')].iloc[0].p)
        else:
            auc = f"{r.auc:.3f}"; dd = '—'; pp = '—'
        sl = slope[(slope.outcome == o) & (slope.model == {'Qwen4-35B（基础）': 'Qwen4 raw', 'logistic 回归': 'Logistic'}.get(label, 'x'))]
        rows.append([CN[o], label, auc, dd, pp, f"{r.brier:.3f}", (f"{sl.iloc[0].cal_slope:.3f}" if len(sl) else '—')])
T2 = pd.DataFrame(rows, columns=['结局', '模型', 'AUC（95% CI）', '与 logistic 的 AUC 差（95% CI）', 'DeLong p', 'Brier', '校准斜率'])
table(d, T2, '表 2. 300 人测试集上的判别与校准。', '注：AUC 与 Brier 用连续分数；AUC 差为 logistic 减该模型（正值表示 LLM 更低）；DeLong p 与 logistic 比较；校准斜率 1 为理想。Platt 后 Brier 0.207、0.118、0.107，斜率 1.035、1.214、1.003，AUC 不变（表 S2）。Muse-30B 的校准斜率为 0.060、0.071、0.057（表 S18），其 token 概率几乎为二值。', fs_=7.2)

rows = []
for o in O3:
    for setting in ['全样本', '外部 2017–2018']:
        models = ['logistic 回归', 'Qwen4-35B', 'Muse-30B']
        for label in models:
            if setting == '全样本':
                if label.startswith('logistic'):
                    r = fs[(fs.outcome == o) & (fs.model == 'Logistic')].iloc[0]
                    rows.append([CN[o], setting, label, f"{r.auc:.3f} ({r.auc_lo:.3f}–{r.auc_hi:.3f})", '参照', '—', f"{r.auc_w:.3f} ({r.auc_w_lo:.3f}–{r.auc_w_hi:.3f})", f"{r.brier:.3f}"])
                elif label.startswith('Qwen4'):
                    r = fs[(fs.outcome == o) & (fs.model == 'Qwen4-35B')].iloc[0]; b = brrd[brrd.outcome == o].iloc[0]
                    p = fsd[(fsd.outcome == o) & (fsd.comparison == 'Logistic vs Qwen4-35B')].iloc[0].p
                    rows.append([CN[o], setting, label, f"{r.auc:.3f} ({r.auc_lo:.3f}–{r.auc_hi:.3f})", (f"{b['diff']:.3f} ({b.lo:.3f}–{b.hi:.3f})").replace('-', '−'), pv(p), f"{r.auc_w:.3f} ({r.auc_w_lo:.3f}–{r.auc_w_hi:.3f})", f"{r.brier:.3f}"])
                else:
                    r = fsm[fsm.outcome == o].iloc[0]; b = brrm[brrm.outcome == o].iloc[0]
                    p = fsmd[(fsmd.outcome == o) & (fsmd.comparison == 'Logistic vs Muse-30B')].iloc[0].p
                    rows.append([CN[o], setting, label, f"{r.auc:.3f} ({r.auc_lo:.3f}–{r.auc_hi:.3f})", (f"{b['diff']:.3f} ({b.lo:.3f}–{b.hi:.3f})").replace('-', '−'), pv(p), f"{r.auc_w:.3f} ({r.auc_w_lo:.3f}–{r.auc_w_hi:.3f})", f"{r.brier:.3f}"])
            else:
                if label.startswith('logistic'):
                    r = ext[(ext.outcome == o) & (ext.model == 'Logistic')].iloc[0]
                    rows.append([CN[o], setting, label, f"{r.auc:.3f}", '参照', '—', f"{r.auc_w:.3f}", f"{r.brier:.3f}"])
                elif label.startswith('Qwen4'):
                    r = exq.loc[o]; p = exd[(exd.outcome == o) & (exd.comparison == 'Logistic vs Qwen4')].iloc[0].p
                    rows.append([CN[o], setting, label, f"{r.auc:.3f} ({r.auc_lo:.3f}–{r.auc_hi:.3f})", '—', pv(p), '—', f"{r.brier:.3f}"])
                else:
                    r = exm.loc[o]; p = exmd[(exmd.outcome == o) & (exmd.comparison == 'Logistic vs Muse')].iloc[0].p
                    rows.append([CN[o], setting, label, f"{r.auc:.3f} ({r.auc_lo:.3f}–{r.auc_hi:.3f})", '—', pv(p), '—', f"{r.brier:.3f}"])
T3 = pd.DataFrame(rows, columns=['结局', '设定', '模型', 'AUC（95% CI）', '加权 AUC 差（95% CI）', 'DeLong p', '加权 AUC（95% CI）', 'Brier'])
table(d, T3, '表 3. 全分析样本与外部 NHANES 2017–2018 样本的判别。', '注：全样本中 Qwen4 与 Muse 均答基础提示，训练模型为五折折外预测，加权 AUC 配对差与 CI 来自平衡重复复制（64 次，Fay 0.5）。外部样本原样应用、未估计加权 AUC；阳性数 168、57、26。Muse 全样本答案来自另一台 GPU 上的独立运行（2.3 节），抑郁的加权差 CI 含 0。', fs_=7.0)

d.add_page_break()
h1(d, '图')
figure(d, os.path.join(FIG, "Figure1_auc_settings_preview.png"), '图 1. 三种评估设定下的 AUC（95% CI）：(A) 300 人测试集；(B) 全分析样本；(C) 外部 NHANES 2017–2018 样本。Muse-30B 的全样本答案来自另一台 GPU 上的单独运行。', 15.8)
figure(d, os.path.join(FIG, "Figure2_calibration_preview.png"), '图 2. Qwen4-35B 基础提示得分在 300 人测试集上的校准；点为预测概率五分位，对角线为完美校准，Platt 参数在另抽的 300 人校准集上拟合。', 15.8)
figure(d, os.path.join(FIG, "Figure3_prompt_sensitivity_preview.png"), '图 3. Qwen4-35B 的提示词敏感性。(A) AUC；(B) 判阳率。虚线为实测患病率。', 15.0)
figure(d, os.path.join(FIG, "Figure4_learning_curve_preview.png"), '图 4. logistic 回归在 300 人测试集上的学习曲线；点为 20 次抽取 n 名标注者的平均 AUC，线为 ±1 SD，虚线为零样本 Qwen4-35B。', 15.8)

d.save(OUT)
print("chinese v5 saved", OUT)
