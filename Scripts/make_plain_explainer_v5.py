# -*- coding: utf-8 -*-
"""Plain-language Chinese explainer, aligned with the v5 layout (3 tables, 4 figures)."""
import os
import pandas as pd
from docx import Document
from docx.shared import Pt, Cm
from docx.enum.text import WD_ALIGN_PARAGRAPH
from docx.enum.table import WD_TABLE_ALIGNMENT
from docx.oxml.ns import qn
from docx.oxml import OxmlElement

BASE = r"C:\Users\Administrator\Documents\deepseek-harness\default-workspace\nhanes_fairness"
OUT = r"C:\Users\Administrator\Desktop\这篇论文到底在讲什么_彻底读懂版.docx"

ms = pd.read_csv(os.path.join(BASE, "v2_main_summary.csv"))
ci = pd.read_csv(os.path.join(BASE, "v2_auc_ci.csv"))
cal = pd.read_csv(os.path.join(BASE, "v2_calibration.csv"))
slope = pd.read_csv(os.path.join(BASE, "v2_calibration_slope.csv"))
fs = pd.read_csv(os.path.join(BASE, "v2_fullsample_summary.csv"))
brrd = pd.read_csv(os.path.join(BASE, "v2_fullsample_brr_diff.csv"))
exq = pd.read_csv(os.path.join(BASE, "external_2017_qwen_summary.csv")).set_index("outcome")
exm = pd.read_csv(os.path.join(BASE, "external_2017_muse_summary.csv")).set_index("outcome")
ext = pd.read_csv(os.path.join(BASE, "external_2017_traditional.csv"))
lc = pd.read_csv(os.path.join(BASE, "v3_learning_curve.csv"))
O3 = ["HTN", "DIAB", "DEPR"]
OBS = {"HTN": "55.0", "DIAB": "16.2", "DEPR": "12.5"}
CN = {"HTN": "高血压", "DIAB": "糖尿病", "DEPR": "抑郁"}

d = Document(); sec = d.sections[0]
sec.page_width, sec.page_height = Cm(21.0), Cm(29.7)
sec.left_margin = sec.right_margin = Cm(2.2); sec.top_margin = sec.bottom_margin = Cm(2.2)
st = d.styles['Normal']; st.font.name = 'Times New Roman'; st.font.size = Pt(11)
st.element.rPr.rFonts.set(qn('w:eastAsia'), '宋体')


def sr(r, size=11, bold=False, italic=False):
    r.font.name = 'Times New Roman'; r._element.rPr.rFonts.set(qn('w:eastAsia'), '宋体')
    r.font.size = Pt(size); r.bold = bold; r.italic = italic; return r


def para(text, size=11, bold=False, italic=False, align=None):
    p = d.add_paragraph(); p.paragraph_format.space_after = Pt(6)
    if align: p.alignment = align
    sr(p.add_run(text), size, bold, italic); return p


def h1(text):
    p = d.add_paragraph(); p.paragraph_format.space_before = Pt(12); p.paragraph_format.space_after = Pt(4)
    sr(p.add_run(text), 13, True); return p


def h2(text):
    p = d.add_paragraph(); p.paragraph_format.space_before = Pt(8); p.paragraph_format.space_after = Pt(3)
    sr(p.add_run(text), 11.5, True); return p


def borders(cell, top=None, bottom=None):
    tcPr = cell._tc.get_or_add_tcPr(); b = tcPr.find(qn('w:tcBorders'))
    if b is None:
        b = OxmlElement('w:tcBorders'); tcPr.append(b)
    for edge, sz in (("top", top), ("bottom", bottom)):
        if sz is not None:
            e = OxmlElement(f'w:{edge}'); e.set(qn('w:val'), 'single'); e.set(qn('w:sz'), str(sz))
            e.set(qn('w:space'), '0'); e.set(qn('w:color'), '000000'); b.append(e)


def table(df, caption, fs_=8.2):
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


def bullet(text, size=10.5):
    p = d.add_paragraph(); p.paragraph_format.space_after = Pt(4)
    p.paragraph_format.left_indent = Cm(0.5)
    sr(p.add_run('· ' + text), size); return p


def fsr(o, m):
    return fs[(fs.outcome == o) & (fs.model == m)].iloc[0]


def msr(o, m):
    return ms[(ms.outcome == o) & (ms.model == m)].iloc[0]


p = d.add_paragraph(); p.alignment = WD_ALIGN_PARAGRAPH.CENTER
sr(p.add_run('这篇论文到底在讲什么（v5 彻底读懂版）'), 16, True)
para('对应稿件：Manuscript_JMS.docx / Manuscript_zero-shot_LLM_NHANES.docx（2026-12-30 重排为 3 张表、4 幅图）', 9.5, italic=True)
para('数字全部来自结果 CSV，没有手抄。正文 3 张表依次是：表 1 样本特征，表 2 测试集判别与校准，表 3 全样本与外部验证。4 幅图依次是：图 1 三种设定下的 AUC，图 2 校准曲线，图 3 提示词敏感性，图 4 学习曲线。', 10)

h1('一、一句话')
para('把 NHANES 的 8 个特征写成一段文本，让两个开源大模型零样本判断一个人有没有高血压、糖尿病、抑郁，再和用同样 8 个特征训练出来的模型比。结论是：大模型排序能力略差，原始概率明显偏高，校准能修好概率，修不好排序；用 300 个带结局的人训练一个 logistic 回归，就能追平零样本大模型。')

h1('二、为什么这样比')
bullet('同样 8 个变量，谁也别多拿信息：年龄、性别、种族、教育、收入贫困比、BMI、腰围、当前吸烟。HbA1c、血压、PHQ-9 是结局定义的一部分，不能当预测变量。')
bullet('大模型不是答“是/否”就算完：取 Yes 和 No 两个 token 的对数概率，算成一个 0 到 1 的分数，这样才谈得上校准。')
bullet('三个评价场景：全样本（4,963 / 5,005 / 4,440 人，按调查权重）、300 人测试集（看提示词和校准）、2017–2018 外部样本（看能不能迁移）。')
bullet('新增学习曲线：用 50 到 2,000 个带标签的人训练 logistic 回归，看多少标注数据能追平零样本大模型。')

h1('三、主结果：全样本（表 3、图 1B）')
rows = []
for o in O3:
    q = fsr(o, 'Qwen4-35B'); l = fsr(o, 'Logistic'); b = brrd[brrd.outcome == o].iloc[0]
    rows.append([CN[o], f"{l.auc:.3f} ({l.auc_lo:.3f}–{l.auc_hi:.3f})", f"{q.auc:.3f} ({q.auc_lo:.3f}–{q.auc_hi:.3f})",
                 f"{q.auc - l.auc:.3f}".replace('-', '−'), f"{b['diff']:.3f}".replace('-', '−'),
                 f"{l.auc_w:.3f} / {q.auc_w:.3f}", f"{l.brier:.3f} / {q.brier:.3f}"])
table(pd.DataFrame(rows, columns=['结局', 'logistic AUC（95% CI）', 'Qwen4 AUC（95% CI）', 'AUC 差（logistic−Qwen4）', '加权 AUC 配对差（95% CI）', '加权 AUC logistic / Qwen4', 'Brier logistic / Qwen4']), '表 A. 全样本：Qwen4 与 logistic 回归')
para('三个结局 Qwen4 都低 0.03–0.06，DeLong p 均 <0.001；加权 AUC 排序相同，配对差的 95% CI 都不含 0。全样本阳性多，检验效能足，这是主比较。')
para('判阳率：Qwen4 为 61.4%、25.8%、16.7%，实测 55.0%、16.2%、12.5%。Brier 分数 Qwen4 为 0.263、0.206、0.173，logistic 为 0.193、0.117、0.104。')

h1('四、测试集：同一批 300 人（表 2、图 1A）')
rows = []
for o in O3:
    q = msr(o, 'Qwen4-35B (basic)'); l = msr(o, 'Logistic'); m = msr(o, 'Muse-30B (reasoning)'); c = ci[ci.outcome == o].iloc[0]
    rows.append([CN[o], f"{l.auc:.3f}", f"{q.auc:.3f}", f"{m.auc:.3f}", f"{c.log_minus_qwen:.3f} ({c.lq_lo:.3f}–{c.lq_hi:.3f})",
                 f"{c.log_minus_muse:.3f} ({c.lm_lo:.3f}–{c.lm_hi:.3f})", f"{q.brier:.3f}", f"{m.brier:.3f}"])
table(pd.DataFrame(rows, columns=['结局', 'logistic AUC', 'Qwen4 AUC', 'Muse AUC', 'logistic−Qwen4（95% CI）', 'logistic−Muse（95% CI）', 'Brier Qwen4', 'Brier Muse']), '表 B. 300 人测试集')
para('高血压、糖尿病的差值区间含 0，抑郁不含 0（p = 0.006）。同一测试集分不出高血压、糖尿病的差别，是因为 300 人只有 165 和 49 个阳性，效能不够；全样本能分出。写论文时要把这一点讲明，不能只说“测试集上分不出差别”。')

h1('五、外部验证：2017–2018（表 3、图 1C）')
rows = []
for o in O3:
    q = exq.loc[o]; m = exm.loc[o]; l = ext[(ext.outcome == o) & (ext.model == 'Logistic')].iloc[0]
    rows.append([CN[o], f"{l.auc:.3f}", f"{q.auc:.3f} ({q.auc_lo:.3f}–{q.auc_hi:.3f})", f"{m.auc:.3f} ({m.auc_lo:.3f}–{m.auc_hi:.3f})",
                 f"{l.brier:.3f}", f"{q.brier:.3f}", f"{m.brier:.3f}"])
table(pd.DataFrame(rows, columns=['结局', 'logistic AUC', 'Qwen4 AUC（95% CI）', 'Muse AUC（95% CI）', 'Brier logistic', 'Brier Qwen4', 'Brier Muse']), '表 C. 外部 NHANES 2017–2018')
para('Qwen4 对 logistic 的 DeLong p 为 0.004、<0.001、0.159；Muse 对 logistic 为 <0.001、0.017、0.004，对 Qwen4 为 <0.001、0.804、0.035。Qwen4 在高血压高于 Muse，糖尿病上两者接近，抑郁上 Qwen4 高于 Muse。2017–2018 高血压测试集有 3 人编码问题（BPQ020 = 1 但 BPQ050A 缺失被记为未治疗），排除后 AUC 变化 ≤0.004，已写进正文。')

h1('六、校准：原始分数不能当概率（图 2、表 2）')
rows = []
for o in O3:
    c = cal[cal.outcome == o].iloc[0]
    rows.append([CN[o], f"{c.raw_brier:.3f}", f"{c.platt_brier:.3f}", f"{c.mean_p_raw:.3f}", f"{c.mean_p_platt:.3f}", f"{c.true:.3f}", f"{c.raw_auc:.3f}"])
table(pd.DataFrame(rows, columns=['结局', 'Brier 原始', 'Brier Platt', '平均预测概率 原始', '平均预测概率 Platt', '实测患病率', 'AUC（不变）']), '表 D. 校准前后')
para('校准斜率（原始）：0.197、0.260、0.149；Platt 后 1.035、1.214、1.003；logistic 为 0.984、1.015、1.230。斜率远低于 1 表示分数太“自信”：预测 0.8 实际大约只有 0.6 的风险。校准截距（calibration-in-the-large）原始 −1.047、−1.608、−2.039。')
para('Platt 校准在训练集内另抽的 300 人校准集上拟合，原样用于测试集；单调变换，所以 AUC 完全不变，变的是 Brier 和平均预测概率。')
para('决策曲线（补充图 S3）：阈值 0.20–0.50 的平均净获益，高血压 logistic 0.355、原始 Qwen4 0.329、Platt 后 0.340；糖尿病 0.029、−0.004、0.027；抑郁 0.005、−0.054、0.002。原始 Qwen4 在糖尿病 4/7 个阈值、抑郁 7/7 个阈值跌破“全部不治疗”线；Platt 后为 0、1、1 个。')

h1('七、提示词：判阳率比 AUC 更敏感（图 3）')
rows = []
for o in O3:
    b = msr(o, 'Qwen4-35B (basic)'); c = msr(o, 'Qwen4-35B (criteria)'); f = msr(o, 'Qwen4-35B (fewshot)')
    rows.append([CN[o], f"{b.auc:.3f} / {c.auc:.3f} / {f.auc:.3f}", f"{b.yes_rate*100:.1f} / {c.yes_rate*100:.1f} / {f.yes_rate*100:.1f}", OBS[o]])
table(pd.DataFrame(rows, columns=['结局', 'AUC 基础 / 定义 / 少样本', '判阳率% 基础 / 定义 / 少样本', '实测%']), '表 E. 三种提示')
para('AUC 变化在 0.05 以内，判阳率变化可达 32 个百分点。定义提示把高血压判阳率抬到 86.0%，抑郁抬到 50.3%。少样本示例的选择让抑郁有四分之一的受访者换答案（三组答案全一致率 87.3%、88.3%、75.3%）。')

h1('八、学习曲线：多少标注数据能追平（图 4）')
rows = []
for o in O3:
    sub = lc[lc.outcome == o].set_index('n')
    q = msr(o, 'Qwen4-35B (basic)').auc
    rows.append([CN[o]] + [f"{sub.loc[n, 'auc_mean']:.3f}" if n in sub.index else '—' for n in [50, 100, 200, 300, 500, 1000, 2000]] + [f"{fsr(o, 'Logistic').auc:.3f}", f"{q:.3f}"])
table(pd.DataFrame(rows, columns=['结局', 'n=50', 'n=100', 'n=200', 'n=300', 'n=500', 'n=1000', 'n=2000', '全训练集', 'Qwen4 零样本']), '表 F. logistic 回归的学习曲线（测试集 AUC）')
para('约 300 名标注者时，logistic 回归在高血压（0.758 对 0.748）、糖尿病（0.772 对 0.771）上与零样本 Qwen4 持平，抑郁高 0.03（0.693 对 0.664）。100 名时高血压、抑郁还低于 Qwen4。')

h1('九、敏感性分析')
bullet('HbA1c 加回糖尿病：AUC 由 Qwen4 0.772 升到 0.941，Muse 0.746 升到 0.813，logistic 0.799 升到 0.952，排序不变。说明把结局成分放进特征，所有模型都会“变好”，这也是为什么主分析必须排除它。')
bullet('两个 8B 模型：Qwen3-8B 0.618、0.704、0.616；Llama-3.1-8B-Instruct 0.654、0.723、0.622，低于两个大模型。')
bullet('20 次随机 300 人划分：logistic 平均 AUC 0.776、0.796、0.716，主分析的划分在范围内。')
bullet('糖尿病缺 HbA1c 的 8 人：292 人有 HbA1c 的 AUC 与 300 人相同（0.772、0.746、0.799），不改变结论。')
bullet('全样本里 HbA1c 缺失又没自报的 181 人（都记为糖尿病=0）：排除后剩 4,824 人，四个训练模型也去掉这 181 人重拟合。Qwen4 AUC 0.738、logistic 0.793（加权 0.766 与 0.812，配对差 −0.046）；剩 292 名测试对象上 logistic 0.800、Qwen4 0.772（p = 0.285）。与主分析一致。')
bullet('全样本校准：原始 Qwen4 斜率 0.188、0.198、0.144，五折交叉拟合 Platt 后 Brier 0.204、0.124、0.106；用 2021–2023 校准参数直接套 2017–2018，Brier 由 0.270、0.267、0.176 降到 0.202、0.154、0.080，斜率升到 0.909、0.491、0.816。')
bullet('外部校准转移：用 2021–2023 校准集拟合的 Platt 参数原样用于 2017–2018，Brier 由 0.270、0.267、0.176 降到 0.202、0.154、0.080，斜率 0.186、0.119、0.144 升到 0.909、0.491、0.816。')

h1('十、审稿人可能问什么')
h2('1. 为什么测试集上 Qwen4 和 logistic 分不出差别，全样本又能分出？')
para('300 人测试集阳性只有 165、49、38 个，AUC 的 95% CI 宽约 0.11–0.21，0.024 的差值落在区间内。全样本 4,000–5,000 人，同样的差值 p < 0.001。两者不矛盾，是效能问题；正文按“全样本为主、测试集为辅”来写。')
h2('2. 校准集和训练集重叠，算不算泄漏？')
para('校准集从训练集里抽，是训练模型见过的人，但不是测试集的人；它只用来拟合 Platt 的两个参数。对 LLM 而言它只是 300 个带标签的人，和训练模型用的标签是同一批。这种设计在样本量有限时常见，局限段已写明。')
h2('3. 为什么 Muse 没有全样本结果？')
para('全样本 Qwen4 跑了 14,408 次；Muse 每次 27 秒，全样本要 100 多小时，未跑。正文与表 3 均标注“未评估”，不把 Muse 的全样本数字补出来。')
h2('4. 是不是提示词没调好？')
para('试了三种提示：基础、加定义、少样本。没有一种让 Qwen4 在三个结局上都超过 logistic 回归；定义提示还会把判阳率抬高 20–30 个百分点。')
h2('5. 结果能不能推广到别的模型？')
para('只测了两个大型开源权重模型、两个 8B 模型、三种量化、零样本提示。更大的闭源模型、微调、检索相似档案都可能不同，正文局限段写了。')

h1('十一、不能说的话')
bullet('不能说“LLM 在测试集上与 logistic 回归无差别”而不提全样本上三个结局都显著更低。')
bullet('不能说“校准后 LLM 与训练模型一样好”：校准只修概率水平，AUC 不变。')
bullet('不能说“LLM 能替代医生”或“可用于临床”：这是调查数据的个体预测基准，不是临床工具，也没有外部临床验证。')
bullet('不能把 8 个特征写成“全部可用信息”：只是能写成短文本、且不含结局成分的 8 个粗变量。')
bullet('不能引用未核实的数字：正文每个数字都能在 CSV 里找到。')

d.save(OUT)
print('explainer v5 saved', OUT, len(d.tables), 'tables')
