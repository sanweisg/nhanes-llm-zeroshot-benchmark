# -*- coding: utf-8 -*-
import os
import pandas as pd, numpy as np
from docx import Document
from docx.shared import Pt, Cm
from docx.enum.text import WD_ALIGN_PARAGRAPH, WD_LINE_SPACING
from docx.enum.table import WD_TABLE_ALIGNMENT
from docx.oxml.ns import qn
from docx.oxml import OxmlElement

BASE = r"C:\Users\Administrator\Documents\deepseek-harness\default-workspace\nhanes_fairness"
PKG = r"C:\Users\Administrator\Desktop\LLM_NHANES_投稿包"

s = pd.read_csv(os.path.join(BASE, "v2_main_summary.csv"))
ci = pd.read_csv(os.path.join(BASE, "v2_auc_ci.csv"))
cal = pd.read_csv(os.path.join(BASE, "v2_calibration.csv"))
t1 = pd.read_csv(os.path.join(BASE, "table1_characteristics_v2.csv"))
sg = pd.read_csv(os.path.join(BASE, "v2_subgroups.csv"))
outlab = {"HTN": "高血压", "DIAB": "糖尿病", "DEPR": "抑郁"}
for o in ["HTN", "DIAB", "DEPR"]:
    s.loc[s.outcome == o, "true_rate"] = pd.read_csv(os.path.join(BASE, f"test300_v2_{o}.csv"))[o].mean()

def fmt(x, n=3):
    if pd.isna(x): return "NA"
    return f"{x:.{n}f}"

def new_doc():
    d = Document(); sec = d.sections[0]
    sec.page_width, sec.page_height = Cm(21.0), Cm(29.7)
    sec.left_margin = sec.right_margin = Cm(2.0); sec.top_margin = sec.bottom_margin = Cm(2.0)
    st = d.styles['Normal']; st.font.name = 'Times New Roman'; st.font.size = Pt(11)
    st.element.rPr.rFonts.set(qn('w:eastAsia'), '宋体')
    st.paragraph_format.line_spacing_rule = WD_LINE_SPACING.ONE_POINT_FIVE
    st.paragraph_format.space_after = Pt(6)
    return d

def set_run(r, size=11, bold=False, italic=False):
    r.font.name = 'Times New Roman'; r._element.rPr.rFonts.set(qn('w:eastAsia'), '宋体')
    r.font.size = Pt(size); r.bold = bold; r.italic = italic; return r

def para(d, text, size=11, bold=False, italic=False, align=None, indent=True, space_after=6):
    p = d.add_paragraph()
    if align: p.alignment = align
    if indent: p.paragraph_format.first_line_indent = Cm(0.74)
    p.paragraph_format.space_after = Pt(space_after)
    set_run(p.add_run(text), size, bold, italic); return p

def h1(d, text):
    p = d.add_paragraph(); p.paragraph_format.space_before = Pt(12); p.paragraph_format.space_after = Pt(4)
    set_run(p.add_run(text), 12, True); return p

def borders(cell, top=None, bottom=None):
    tcPr = cell._tc.get_or_add_tcPr(); b = tcPr.find(qn('w:tcBorders'))
    if b is None: b = OxmlElement('w:tcBorders'); tcPr.append(b)
    for edge, sz in (('top', top), ('bottom', bottom)):
        if sz is not None:
            el = OxmlElement('w:' + edge); el.set(qn('w:val'), 'single'); el.set(qn('w:sz'), str(sz))
            el.set(qn('w:space'), '0'); el.set(qn('w:color'), '000000'); b.append(el)

def table(d, df, caption, note=None, fs=8.0, first_left=True):
    cp = d.add_paragraph(); cp.paragraph_format.space_before = Pt(8); cp.paragraph_format.space_after = Pt(3)
    set_run(cp.add_run(caption), 9.5, True)
    t = d.add_table(rows=len(df) + 1, cols=len(df.columns)); t.alignment = WD_TABLE_ALIGNMENT.CENTER
    for j, c in enumerate(df.columns):
        cell = t.cell(0, j); cell.text = ''; p = cell.paragraphs[0]; p.alignment = WD_ALIGN_PARAGRAPH.CENTER
        set_run(p.add_run(str(c)), fs, True)
    for i, (_, row) in enumerate(df.iterrows()):
        for j, v in enumerate(row):
            cell = t.cell(i + 1, j); cell.text = ''; p = cell.paragraphs[0]
            p.alignment = WD_ALIGN_PARAGRAPH.LEFT if (j == 0 and first_left) else WD_ALIGN_PARAGRAPH.CENTER
            set_run(p.add_run(str(v)), fs)
    for j in range(len(df.columns)):
        borders(t.cell(0, j), top=12, bottom=6); borders(t.cell(len(df), j), bottom=12)
    if note:
        np_ = d.add_paragraph(); np_.paragraph_format.space_before = Pt(2)
        set_run(np_.add_run(note), 8.0, italic=True)

def figure(d, path, caption, w=15.5):
    p = d.add_paragraph(); p.alignment = WD_ALIGN_PARAGRAPH.CENTER
    p.add_run().add_picture(path, width=Cm(w))
    cp = d.add_paragraph(); cp.paragraph_format.space_after = Pt(8); set_run(cp.add_run(caption), 9.0)

T1 = pd.DataFrame([
 ['年龄（岁）', fmt(t1.age.iloc[0], 1), fmt(t1.age.iloc[1], 1), fmt(t1.age.iloc[2], 1)],
 ['女性（%）', fmt(t1.female.iloc[0], 1), fmt(t1.female.iloc[1], 1), fmt(t1.female.iloc[2], 1)],
 ['非西班牙裔白人（%）', fmt(t1.nhw.iloc[0], 1), fmt(t1.nhw.iloc[1], 1), fmt(t1.nhw.iloc[2], 1)],
 ['非西班牙裔黑人（%）', fmt(t1.nhb.iloc[0], 1), fmt(t1.nhb.iloc[1], 1), fmt(t1.nhb.iloc[2], 1)],
 ['墨西哥裔美国人（%）', fmt(t1.mexam.iloc[0], 1), fmt(t1.mexam.iloc[1], 1), fmt(t1.mexam.iloc[2], 1)],
 ['其他种族/民族（%）', fmt(t1.other.iloc[0], 1), fmt(t1.other.iloc[1], 1), fmt(t1.other.iloc[2], 1)],
 ['大专及以上（%）', fmt(t1.college.iloc[0], 1), fmt(t1.college.iloc[1], 1), fmt(t1.college.iloc[2], 1)],
 ['收入贫困比', fmt(t1.pir.iloc[0], 1), fmt(t1.pir.iloc[1], 1), fmt(t1.pir.iloc[2], 1)],
 ['体质指数（kg/m²）', fmt(t1.bmi.iloc[0], 1), fmt(t1.bmi.iloc[1], 1), fmt(t1.bmi.iloc[2], 1)],
 ['腰围（cm）', fmt(t1.waist.iloc[0], 1), fmt(t1.waist.iloc[1], 1), fmt(t1.waist.iloc[2], 1)],
 ['当前吸烟（%）', fmt(t1.smoke.iloc[0], 1), fmt(t1.smoke.iloc[1], 1), fmt(t1.smoke.iloc[2], 1)],
 ['加权患病率（%）', fmt(t1.prev_w.iloc[0], 1), fmt(t1.prev_w.iloc[1], 1), fmt(t1.prev_w.iloc[2], 1)],
 ['未加权患病率（%）', fmt(t1.prev_unw.iloc[0], 1), fmt(t1.prev_unw.iloc[1], 1), fmt(t1.prev_unw.iloc[2], 1)],
 ['分析样本量', f"{int(t1.n.iloc[0]):,}", f"{int(t1.n.iloc[1]):,}", f"{int(t1.n.iloc[2]):,}"],
], columns=['特征', '高血压', '糖尿病', '抑郁'])

order = ["Qwen4-35B (basic)", "Muse-30B (reasoning)", "Logistic", "Random forest", "XGBoost", "LightGBM"]
cn = {"Qwen4-35B (basic)": "Qwen4-35B（基础）", "Muse-30B (reasoning)": "Muse-30B（推理）", "Logistic": "Logistic 回归",
      "Random forest": "随机森林", "XGBoost": "XGBoost", "LightGBM": "LightGBM"}
rows = []
for o in ["HTN", "DIAB", "DEPR"]:
    for m in order:
        r = s[(s.outcome == o) & (s.model == m)].iloc[0]
        rows.append([outlab[o], cn[m], fmt(r.acc), fmt(r.bacc), fmt(r.sens), fmt(r.spec), fmt(r.mcc), fmt(r.auc), fmt(r.auc_w), fmt(r.brier), fmt(r.yes_rate * 100, 1)])
T2 = pd.DataFrame(rows, columns=['结局', '模型', '准确率', '平衡准确率', '敏感度', '特异度', 'MCC', 'AUC', '加权 AUC', 'Brier', '判阳性（%）'])

rows = []
for o in ["HTN", "DIAB", "DEPR"]:
    for pr, lab in [("basic", "基础"), ("criteria", "加定义"), ("fewshot", "少样本")]:
        r = s[(s.outcome == o) & (s.model == f"Qwen4-35B ({pr})")].iloc[0]
        rows.append([outlab[o], lab, fmt(r.auc), fmt(r.auc_w), fmt(r.brier), fmt(r.acc), fmt(r.bacc), fmt(r.sens), fmt(r.spec), fmt(r.yes_rate * 100, 1)])
T3 = pd.DataFrame(rows, columns=['结局', '提示词', 'AUC', '加权 AUC', 'Brier', '准确率', '平衡准确率', '敏感度', '特异度', '判阳性（%）'])

rows = []
for _, r in ci.iterrows():
    rows.append([outlab[r.outcome], f"{r.logistic:.3f}（{r.logistic_lo:.3f}–{r.logistic_hi:.3f}）",
                 f"{r.qwen:.3f}（{r.qwen_lo:.3f}–{r.qwen_hi:.3f}）", f"{r.muse:.3f}（{r.muse_lo:.3f}–{r.muse_hi:.3f}）",
                 f"{r.log_minus_qwen:.3f}（{r.lq_lo:.3f}–{r.lq_hi:.3f}）", f"{r.log_minus_muse:.3f}（{r.lm_lo:.3f}–{r.lm_hi:.3f}）",
                 f"{r.qwen_minus_muse:.3f}（{r.qm_lo:.3f}–{r.qm_hi:.3f}）"])
T4 = pd.DataFrame(rows, columns=['结局', 'Logistic AUC（95% CI）', 'Qwen4 AUC（95% CI）', 'Muse AUC（95% CI）', 'Logistic − Qwen4', 'Logistic − Muse', 'Qwen4 − Muse'])

rows = []
for _, r in cal.iterrows():
    rows.append([outlab[r.outcome], fmt(r.raw_brier), fmt(r.platt_brier), fmt(r.raw_auc), fmt(r.platt_auc),
                 fmt(r.mean_p_raw), fmt(r.mean_p_platt), fmt(r.true)])
T5 = pd.DataFrame(rows, columns=['结局', 'Brier（原始）', 'Brier（Platt）', 'AUC（原始）', 'AUC（Platt）', '平均预测概率（原始）', '平均预测概率（Platt）', '实测患病率'])

a = sg[sg.group == "ageg"].copy()
a["age"] = a.level.replace({"(17, 40]": "20–40", "(40, 60]": "41–60", "(60, 80]": "61–80"})
rows = []
for o in ["HTN", "DIAB", "DEPR"]:
    for age in ["20–40", "41–60", "61–80"]:
        q_ = a[(a.outcome == o) & (a.age == age) & (a.model == "qwen")].iloc[0]
        m_ = a[(a.outcome == o) & (a.age == age) & (a.model == "muse")].iloc[0]
        rows.append([outlab[o], age, str(int(q_.n)), fmt(q_.true_rate * 100, 1), fmt(q_.pred_rate * 100, 1), fmt(m_.pred_rate * 100, 1), fmt(q_.bacc), fmt(m_.bacc)])
T6 = pd.DataFrame(rows, columns=['结局', '年龄（岁）', 'n', '实测阳性（%）', 'Qwen4 判阳性（%）', 'Muse 判阳性（%）', 'Qwen4 平衡准确率', 'Muse 平衡准确率'])

d = new_doc()
p = d.add_paragraph(); p.alignment = WD_ALIGN_PARAGRAPH.CENTER
set_run(p.add_run('开源大语言模型基于国家调查个体画像零样本预测心血管代谢与心理健康结局：基于 NHANES 2021–2023 与传统机器学习的基准比较'), 15, True)
p = d.add_paragraph(); p.alignment = WD_ALIGN_PARAGRAPH.CENTER; set_run(p.add_run('闫锦路'), 11, True)
p = d.add_paragraph(); p.alignment = WD_ALIGN_PARAGRAPH.CENTER; set_run(p.add_run('ORCID: 0009-0002-5072-3509'), 10.5)
p = d.add_paragraph(); p.alignment = WD_ALIGN_PARAGRAPH.CENTER; set_run(p.add_run('华北理工大学公共卫生学院，河北唐山'), 10.5)
p = d.add_paragraph(); p.alignment = WD_ALIGN_PARAGRAPH.CENTER; set_run(p.add_run('通讯作者：闫锦路，jinlu@stu.ncst.edu.cn'), 10.5)
p = d.add_paragraph(); p.alignment = WD_ALIGN_PARAGRAPH.CENTER; set_run(p.add_run('原创研究；表 6 个；图 7 幅'), 9.5, italic=True)

h1(d, '摘要')
para(d, '背景：大语言模型（LLM）可以把一行调查数据转成文本后直接给出预测，无需针对任务训练。当 LLM 与传统模型都用概率估计来评分、且预测变量中不含结局定义成分时，两者的表现如何比较，尚不清楚。本研究在 NHANES 2021–2023 数据上，将两个开源 LLM（另以两个 8B 模型作敏感性分析）与四个训练模型在高血压、糖尿病和抑郁预测上进行比较。', 10.5)
para(d, '方法：纳入 20 岁及以上成年人。使用 8 个特征：年龄、性别、种族/民族、教育、收入贫困比、体质指数、腰围、当前吸烟。HbA1c、血压和 PHQ-9 条目因属于结局定义，不作为预测变量。每个结局以分层抽样的 300 人作为测试集（随机种子 42），其余作为训练集。训练 logistic 回归、随机森林、XGBoost 和 LightGBM。Qwen4-35B-A3B 接受三种零样本提示（基础、加结局定义、少样本）；Muse-Glimmer-1.5-30B 接受基础提示并开启低强度推理。连续评分由 Yes/No token 的对数概率得到；二分类回答另行分析。校准用 Platt 缩放，在从训练集抽取的独立 300 人校准集上拟合。AUC 的 95% 置信区间来自 2,000 次 bootstrap 重抽样，AUC 差值用 DeLong 检验；另分析校准斜率与决策曲线。敏感性分析包括：糖尿病预测变量加回 HbA1c、少样本提示换用两组随机示例、以及两个 8B 模型（Qwen3-8B、Llama-3.1-8B-Instruct）。', 10.5)
para(d, '结果：分析样本分别为高血压 4,963 人、糖尿病 5,005 人、抑郁 4,440 人。logistic 回归、Qwen4（基础）和 Muse 的 AUC 在高血压为 0.772、0.748、0.668；糖尿病为 0.799、0.771、0.747；抑郁为 0.749、0.664、0.676。与 logistic 回归的 AUC 差值：高血压 Qwen4 0.024（95% CI −0.011–0.059）、Muse 0.104（0.053–0.156）；糖尿病 0.028（−0.025–0.081）、0.052（−0.015–0.120）；抑郁 0.085（0.029–0.146）、0.073（−0.018–0.168）。Qwen4 的 Brier 分数为 0.261、0.175、0.198，logistic 回归为 0.192、0.114、0.101。独立 Platt 校准使 Qwen4 的 Brier 分数降至 0.207、0.118、0.107，AUC 不变。Qwen4 将 64.0%、25.0%、20.3% 的受访者判为阳性，Muse 为 71.0%、38.7%、28.7%，实测患病率为 55.0%、16.3%、12.7%。DeLong 检验 Qwen4 与 logistic 回归的 p 值为高血压 0.160、糖尿病 0.299、抑郁 0.006。原始 Qwen4 评分的校准斜率为 0.15–0.26，Platt 校准后为 1.00–1.21。糖尿病预测变量加回 HbA1c 后，Qwen4 在 292 名有 HbA1c 的测试对象上的 AUC 从 0.772 升至 0.941。两个 8B 模型的 AUC 为 0.618–0.723，低于两个较大模型。全样本上，Qwen4 的 AUC 为 0.737、0.737、0.657，logistic 回归为 0.767、0.792、0.701（DeLong 检验 p 均 <0.001）。在 NHANES 2017–2018 中，Qwen4 的 AUC 为 0.750、0.653、0.646，logistic 回归为 0.801、0.740、0.712。', 10.5)
para(d, '结论：使用连续 token 概率评分且预测变量不含结局成分时，在 300 人测试集上 Qwen4-35B 在高血压和糖尿病上与 logistic 回归无法区分、在抑郁上判别力更低，在全样本上三个结局都略低于 logistic 回归；Muse-30B 三个结局均低于 logistic 回归。两个 LLM 都高估阳性，独立 Platt 校准缩小了大部分 Brier 分数差距但不改变判别力。零样本 LLM 可作为部分调查结局的筛查基线，但不能替代训练好的模型。', 10.5)
p = d.add_paragraph(); set_run(p.add_run('关键词：'), 10.5, True); set_run(p.add_run('大语言模型；零样本预测；NHANES；表格数据；校准；机器学习'), 10.5)

h1(d, '1 引言')
para(d, '大语言模型可以把一行表格数据转成文本后直接给出预测，无需针对任务训练。这种零样本能力促使研究者把 LLM 当作通用的临床与调查数据预测器，包括将语言模型作为真实世界健康数据估计量的工作，以及在标签稀缺的表格分类中使用 LLM 的工作 [1,2]。预测模型研究和 LLM 研究的报告规范已经发布 [11,12]，健康系统尺度的 LLM 已在结构化病历上得到评估 [13–17]，早期工作也考察了用 LLM 做表格数据的少样本分类 [18,19]。一个零样本提示、未经针对任务训练的 LLM，能否在该调查上与用同一批数据训练出来的模型同样好地对个体排序，是一个有直接实践后果的实证问题。')
para(d, 'NHANES 这类健康调查是合适的检验场景：变量精简，结局定义明确，抽样设计复杂。基于 NHANES 的机器学习基准研究很多，可解释模型被广泛报告 [3–7]。不少文献也提醒，复杂调查的机器学习分析必须考虑抽样权重和设计变量 [8,9]。但这两类研究都没有回答：通用 LLM 能否零样本预测个体调查结局；在同一测试集上评分时，它的错误与训练模型又有何不同。')
para(d, '本研究在 NHANES 2021–2023 的三个结局（高血压、糖尿病、抑郁）上，比较两个开源 LLM（Qwen4-35B-A3B、Muse-Glimmer-1.5-30B）与四个训练模型。比较内容包括判别力、校准、提示词敏感性和亚组表现。目的是测量零样本 LLM 预测在哪些地方成功或失败，而不是提出新的预测器。')

h1(d, '2 方法')
h1(d, '2.1 数据与结局')
para(d, '使用 NHANES 2021–2023 周期（文件 DEMO_L、BPXO_L、BMX_L、GHB_L、DIQ_L、DPQ_L、BPQ_L、SMQ_L），这是美国非机构化人群的分层多阶段概率样本 [10]。纳入 20 岁及以上成年人（教育程度只对 20 岁及以上者记录，18–19 岁的 273 人无教育信息，已排除），加权估计使用体格检查权重 WTMEC2YR。')
para(d, '三个二分类结局预先定义。高血压：现有示波法读数的平均收缩压 ≥130 mmHg 或平均舒张压 ≥80 mmHg，或正在服用降压药（BPQ150 = 1）。糖尿病：HbA1c ≥6.5% 或自报诊断（DIQ010 = 1）。抑郁：患者健康问卷-9（PHQ-9）得分 ≥10；只有九个条目全部回答时才计分，任一条目缺失按缺失处理。BPQ150（2021–2023）或 BPQ050A（2017–2018）缺失按未服降压药处理，HbA1c 缺失按无实验室证据处理，DIQ010 = 3（临界）按无自报诊断处理。')
para(d, '8 个特征为年龄、性别、种族/民族（5 类）、教育（5 类）、收入贫困比、体质指数、腰围、当前吸烟。当前吸烟定义为：一生吸烟至少 100 支（SMQ020 = 1）且现在每天或有时吸烟（SMQ040 = 1 或 2）；既往吸烟和从不吸烟均记为非当前吸烟。HbA1c 是糖尿病定义的一部分，不作为预测变量；血压、降压药和 PHQ-9 条目同样排除，因此预测变量中不含任何结局成分。该结局分析中，8 个特征或结局缺失者被排除（表 1）。')
h1(d, '2.2 数据划分与传统模型')
para(d, '每个结局的分析样本按结局分层随机划分：300 人作为测试集，其余作为训练集（随机种子 42）。测试集为固定 300 人，约占各分析样本的 6%。在训练集上训练四个模型：logistic 回归（连续特征标准化，分类特征 one-hot 编码）、随机森林（300 棵树，最大深度 8，最小叶节点 20）、XGBoost（300 棵树，最大深度 4，学习率 0.05，行与列子采样 0.8）、LightGBM（与 XGBoost 相同设置）。另加入全阴分类器；糖尿病另加两条确定性规则（HbA1c ≥6.5%；HbA1c ≥6.5% 或自报诊断）作为参照。')
h1(d, '2.3 大语言模型')
para(d, '两个 LLM 均通过 llama.cpp（build b13435，上下文 4096 token）在单块消费级 GPU（NVIDIA GeForce RTX 4080 Laptop，12 GB 显存）本地运行。单次调用 Qwen4-35B-A3B 约 0.9 秒，Muse-Glimmer-1.5-30B 约 27 秒；两个模型都在本地运行，没有 API 费用。Qwen4-35B-A3B（UD-IQ4_XS 量化）关闭思考模式，温度 0，最多输出 4 个 token。Muse-Glimmer-1.5-30B（UD-Q3_K_XL 量化）推理强度设为低，温度 0，最多输出 600 个 token；一条截断回答以 900 token 重跑。带 Markdown 格式的回答在解析前先规范化。Qwen4 以回答首词为“Yes”判阳性、“No”判阴性；Muse 的回答含一段简短推理，取内容中最后一个“Yes”或“No” token 判定。Qwen4 记录首个内容位置上 top-10 候选 token 的对数概率，Muse 记录该 Yes/No token 位置上 top-20 候选 token 的对数概率；两者都把等于 Yes 或 No 的候选 token 概率按 exp(log p_Yes) / [exp(log p_Yes) + exp(log p_No)] 归一化为“Yes”的概率，作为连续评分。全部 900 条 Muse 回答均以 Yes 或 No 结束。')
para(d, '每名受访者的画像写成 8 行文本。Qwen4 接受三种提示格式：基础提示询问是否患有该结局并要求只答 Yes/No；定义提示加入 2.1 节的结局定义；少样本提示在目标画像前加入训练集中的 4 个带标签画像（2 阳 2 阴）。Muse 只接受基础提示。完整提示文本见附录 A。')
para(d, '另加入两个较小的开源模型作为敏感性分析：Qwen3-8B（Q4_K_M 量化，关闭思考，温度 0，最多输出 8 个 token）和 Llama-3.1-8B-Instruct（Q4_K_M 量化，温度 0，最多输出 8 个 token）。二者均使用基础提示，评分方式与较大模型相同；1,800 条回答全部以 Yes 或 No 结束。少样本稳定性分析另从训练集用独立随机种子（101、202）抽取两组示例，每组 2 阳 2 阴，重新查询全部测试集（1,800 次调用）。')
h1(d, '2.4 指标与统计分析')
para(d, '报告准确率、平衡准确率、敏感度、特异度、Matthews 相关系数（MCC）、AUC、加权 AUC（使用 WTMEC2YR）、Brier 分数和 0.5 阈值下判为阳性的比例。AUC 和 Brier 分数使用连续 token 概率评分；准确率等分类指标使用二分类回答。AUC 的 95% 置信区间来自对 300 人测试集的 2,000 次 bootstrap 重抽样；logistic 回归与各 LLM 之间、两个 LLM 之间的 AUC 差值使用同一批重抽样。')
para(d, 'Qwen4 基础提示评分的校准用 Platt 缩放评估：在从训练集按结局分层随机抽取的独立 300 人校准集上拟合，原样应用于测试集。该校准集从训练集中抽取，训练模型拟合时已包含这些受访者；它与测试集不重叠，仅用于估计 Platt 参数。由于 Platt 缩放是单调变换，AUC 不变。为考察阈值选择，训练模型的 Youden 阈值在训练集上选取，Qwen4 的阈值在校准集上选取，再应用于测试集。按年龄和性别分层，报告预测阳性率与平衡准确率。加权 AUC 使用 WTMEC2YR；未对 300 人测试集做设计基础方差估计，亚组估计为描述性。分析使用 Python 3.12（pandas 2.3、scikit-learn 1.9、XGBoost 3.4、LightGBM 4.7）和 R 4.6.1（ggplot2 4.0.3）。')
para(d, '模型间 AUC 差值用 DeLong 检验（配对 ROC 曲线）。校准另以校准截距、校准斜率（结局对预测概率 logit 的 logistic 回归）和校准大法（斜率固定为 1）概括。平衡准确率和 Brier 分数的 95% 置信区间来自对测试集的 2,000 次 bootstrap 重抽样。决策曲线比较阈值概率 0.05–0.60 的净获益。亚组按性别、年龄组、种族/民族和教育划分；亚组内平衡准确率的置信区间来自 1,000 次 bootstrap 重抽样。HbA1c 敏感性分析仅针对糖尿病，将 HbA1c 加入 8 个特征，重新拟合四个训练模型，并对 292 名有 HbA1c 的测试对象重新调用 Qwen4 和 Muse，所有比较均在这 292 人上进行。少样本稳定性以三组示例下 AUC 与平衡准确率的均值和标准差，以及三组示例给出相同回答的比例概括。为评估训练模型对划分的依赖，另用 20 个随机种子（0–19）重复 300 人测试划分，并在每次划分中重新拟合四个模型。')
h1(d, '2.5 外部验证')
para(d, 'NHANES 2017–2018（J 周期；文件 DEMO_J、BPX_J、BMX_J、GHB_J、DIQ_J、DPQ_J、BPQ_J、SMQ_J）作为外部验证样本（同一调查的不同周期）。结局和 8 个特征的定义与 2.1 节相同，只有两处因周期不同而调整：血压取自听诊法读数（BPX_J，最多三次读数均值），而非示波法读数；降压药使用为 BPQ050A = 1。每个结局按结局分层随机抽取 300 人（种子 42）。在 2021–2023 训练集上拟合的四个模型原样应用，Qwen4-35B 和 Muse-30B 用基础提示零样本作答（Muse 为低强度推理）；未在 2017–2018 数据上重新拟合任何模型。AUC 的 95% 置信区间来自 2,000 次 bootstrap 重抽样，AUC 差值用 DeLong 检验。')

h1(d, '2.6 全样本评估')
para(d, '由于单次 300 人测试集精度有限，主比较另在全部解析样本上重复一次。Qwen4-35B 对每名受访者回答基础提示（三个结局分别为 4,963、5,005、4,440 人）。四个训练模型在同一批样本上用五折分层交叉验证评估：每名受访者得到一个折外预测概率，特征和超参数与 2.2 节相同。AUC 的 95% 置信区间来自 1,000 次 bootstrap 重抽样。加权 AUC 另用平衡重复复制（64 次重复，Fay 系数 0.5，使用分层与 PSU 变量 SDMVSTRA、SDMVPSU）给出 95% 置信区间，以报告加权估计的设计基础不确定性，而不是假设其为零。AUC 差值用 DeLong 检验。')
h1(d, '3 结果')
h1(d, '3.1 样本特征')
para(d, '高血压、糖尿病、抑郁的分析样本分别为 4,963、5,005、4,440 人。加权平均年龄约 49 岁，女性约 51%，非西班牙裔白人占 62–65%。加权当前吸烟率为 14.8–15.0%。加权患病率分别为高血压 49.1%、糖尿病 13.2%、抑郁 12.1%；未加权患病率分别为 55.0%、16.2%、12.5%（表 1）。三个测试集的阳性数分别为 165、49、38。')
h1(d, '3.2 与传统模型的判别力比较')
para(d, '表 2 和图 1 在同一批 300 人测试集上比较各模型。训练模型中 logistic 回归的 AUC 最高：高血压 0.772，糖尿病 0.799，抑郁 0.749；随机森林、XGBoost、LightGBM 为 0.687–0.792。Qwen4 基础提示的 AUC 分别为 0.748、0.771、0.664，Muse 分别为 0.668、0.747、0.676。')
para(d, '表 4 给出差值的 bootstrap 置信区间。Qwen4 与 logistic 回归的 AUC 差值在高血压为 0.024（95% CI −0.011–0.059），糖尿病为 0.028（−0.025–0.081），两者均包含 0；抑郁为 0.085（0.029–0.146）。Muse 与 logistic 回归的差值在高血压为 0.104（0.053–0.156），糖尿病为 0.052（−0.015–0.120），抑郁为 0.073（−0.018–0.168）。Qwen4 在高血压上高于 Muse（0.079，0.023–0.134）；糖尿病差值为 0.024（−0.046–0.093），抑郁为 −0.012（−0.088–0.065）。')
para(d, 'DeLong 检验结果一致：Qwen4 对 logistic 回归 p 值为高血压 0.160、糖尿病 0.299、抑郁 0.006；Muse 对 logistic 回归 p 值为高血压 <0.001、糖尿病 0.130、抑郁 0.123；Qwen4 对 Muse 为高血压 0.003、糖尿病 0.516、抑郁 0.768。')
h1(d, '3.3 默认阈值下的二分类')
para(d, '0.5 阈值下，Qwen4（基础）在高血压的敏感度 0.800、特异度 0.556，糖尿病 0.551、0.809，抑郁 0.395、0.824；平衡准确率分别为 0.678、0.680、0.610（表 2）。logistic 回归的平衡准确率为 0.721、0.563、0.500，敏感度为 0.812、0.143、0.000；该阈值下它将 3.7% 的受访者判为糖尿病、0% 判为抑郁，实测患病率分别为 16.3% 和 12.7%。全阴分类器在糖尿病和抑郁的准确率为 0.837 和 0.873，说明单看准确率对这两个结局没有信息量。')
h1(d, '3.4 Qwen4 的提示词敏感性')
para(d, '表 3 和图 2 展示提示词措辞的影响。AUC 随提示变化不大：高血压为基础 0.748、加定义 0.749、少样本 0.754；糖尿病 0.771、0.779、0.735；抑郁 0.664、0.700、0.741。加定义使高血压预测阳性率升至 86.0%、抑郁升至 50.3%，实测为 55.0% 和 12.7%；少样本提示为 61.7% 和 29.3%。糖尿病加定义使阳性率从 25.0% 升至 40.7%，少样本为 52.7%。')
h1(d, '3.5 校准与预测阳性率')
para(d, 'Qwen4 在三个结局上都高估阳性（图 4）：平均预测概率为 0.615、0.255、0.217，实测为 0.550、0.163、0.127；Brier 分数为 0.261、0.175、0.198（表 2）。Muse 将 71.0%、38.7%、28.7% 的受访者判为阳性，Brier 分数为 0.320、0.303、0.267。表 5 报告独立 Platt 校准：Brier 分数降至 0.207、0.118、0.107，平均预测概率变为 0.561、0.158、0.133；AUC 不变（0.748、0.771、0.664）。')
para(d, '失真最大的是年龄亚组（表 6、图 5）。61–80 岁组中，Qwen4 将 88.3%、Muse 将 98.5% 判为高血压，实测 73.7%；糖尿病 Muse 判 55.7% 阳性，实测 23.0%；抑郁分别有 22.1% 和 27.0% 被判阳性，实测 10.7%。20–40 岁组中，Qwen4 判 13.0%、Muse 判 20.8% 为高血压，实测 23.4%。性别亚组见补充表 S3。')
para(d, '校准斜率印证了原始 LLM 评分的失准（表 S12）。原始 Qwen4 评分的校准斜率为 0.197、0.260、0.149，Platt 校准后为 1.035、1.214、1.003，logistic 回归为 0.984、1.015、1.230；校准大法在原始 Qwen4 为 −1.047、−1.608、−2.039，Platt 校准后为 −0.053、0.044、−0.053。决策曲线（图 6）给出的结果与校准一致：阈值 0.30 时，高血压净获益为 logistic 回归 0.384、原始 Qwen4 0.360、Platt 校准 Qwen4 0.377、Muse 0.367（全部治疗 0.357）；糖尿病为 0.040、0.016、0.049、0.010；抑郁为 −0.003、−0.039、0.000、−0.018。原始 Qwen4 和 Muse 在糖尿病、抑郁的阈值高于约 0.2 后跌破“全部不治疗”线，Platt 校准 Qwen4 与 logistic 回归则维持在 0 附近（最低 −0.003）。')
h1(d, '3.6 敏感性与稳健性分析')
para(d, '将 HbA1c 加入糖尿病预测变量后（292 名有 HbA1c 的测试对象），所有模型的判别力都提高：AUC 从 0.772 升至 0.941（Qwen4）、0.746 升至 0.813（Muse）、0.799 升至 0.952（logistic 回归）、0.792 升至 0.975（随机森林）、0.784 升至 0.962（XGBoost）、0.771 升至 0.963（LightGBM）。0.5 阈值下平衡准确率从 0.683 升至 0.844（Qwen4）、0.721 升至 0.878（Muse），logistic 回归为 0.890（表 S8）。两个 LLM 对 HbA1c 的用法不同：Qwen4 进一步高估阳性（判阳率 32.5%，实测 16.8%；Brier 0.160），Muse 则接近训练模型（判阳率 12.7%；Brier 0.041，logistic 回归为 0.037）。训练模型的 AUC 仍高于两个 LLM。')
para(d, '三组随机少样本示例下，平均 AUC 为高血压 0.738（SD 0.015）、糖尿病 0.764（0.026）、抑郁 0.702（0.039）；平均平衡准确率为 0.672、0.685、0.633。预测阳性率的波动大于判别力：高血压 61.7–79.0%，糖尿病 52.7–64.7%，抑郁 29.3–61.7%。三组示例给出相同回答的比例为 87.3%、88.3%、75.3%（表 S9）。')
para(d, '两个 8B 模型的表现低于较大模型（表 S10）。Qwen3-8B 的 AUC 为 0.618、0.704、0.616，Llama-3.1-8B-Instruct 为 0.654、0.723、0.622（高血压、糖尿病、抑郁）；平衡准确率为 0.496–0.653。Qwen3-8B 在三个结局上都高估阳性（判阳率 75.0%、59.7%、55.0%）；Llama-3.1-8B-Instruct 在高血压和糖尿病上高估（63.0%、56.0%），但几乎不判抑郁（0.7%，实测 12.7%）。')
para(d, '按性别和教育的平衡准确率见图 7 和表 S13。性别差异较小（0.544–0.728），置信区间重叠。在高血压上，Qwen4 对小于高中学历（0.609，95% CI 0.460–0.755）和高中学历者（0.545，0.432–0.661）的平衡准确率低于大专及以上者（0.695，0.631–0.760）；Muse 的排序相同（0.651、0.614、0.663）。置信区间重叠。教育亚组中，两个较低学历组为 32–62 人，大专及以上组为 205–206 人。')

para(d, '补充材料另报告三项稳健性检查。20 次随机 300 人测试划分下，logistic 回归的平均 AUC 为高血压 0.776（SD 0.031）、糖尿病 0.796（0.027）、抑郁 0.716（0.034）；其余训练模型平均 AUC 为 0.688–0.793，SD 为 0.027–0.034（表 S17）。主分析所用单次划分（0.772、0.799、0.749）在三个结局的划分范围内（logistic 回归分别为 0.716–0.844、0.749–0.848、0.639–0.771）。')
para(d, '所有 LLM 原始评分的校准斜率都远低于 1：Muse 为 0.060、0.071、0.057，Qwen3-8B 为 0.033、0.066、0.044，Llama-3.1-8B-Instruct 为 0.142、0.217、0.211，Qwen4 为 0.197、0.260、0.149，logistic 回归为 0.984、1.015、1.230（表 S18）。可见所有 LLM 评分都过度自信，Muse 和 Qwen3-8B 最严重。两个 8B 模型在三个结局上的 AUC 也都低于 logistic 回归（DeLong 检验 p ≤ 0.018；表 S19）。')
h1(d, '3.7 外部验证')
para(d, '2017–2018 测试集中，高血压、糖尿病、抑郁的阳性人数分别为 168、57、26。logistic 回归的 AUC 为 0.801、0.740、0.712，其余训练模型为 0.663–0.792。Qwen4 为 0.750（95% CI 0.693–0.804）、0.653（0.578–0.726）、0.646（0.527–0.763）；与 logistic 回归的 DeLong 检验 p 值为 0.004、<0.001、0.159。Qwen4 判阳率为 61.3%、28.0%、20.3%，实测为 56.0%、19.0%、8.7%，Brier 分数为 0.270、0.267、0.176（表 S16）。开发周期的模式在外部队列中保持不变：高血压和糖尿病上 Qwen4 低于 logistic 回归，抑郁上接近。2017–2018 高血压测试集中，3 名血压正常但自报曾诊断高血压（BPQ020 = 1）、BPQ050A 缺失的受访者被编码为未服药；排除后 AUC 由 logistic 回归 0.801 变为 0.798、Qwen4 由 0.750 变为 0.746、Muse 由 0.656 变为 0.655。 Muse-30B 以低推理强度回答同一批外部测试集，AUC 为 0.656（95% CI 0.594–0.720）、0.660（0.578–0.741）、0.525（0.398–0.656）；与 logistic 回归的 DeLong 检验 p 值为 <0.001、0.017、0.004，与 Qwen4 为 <0.001、0.804、0.035。其判阳率为 65.7%、39.3%、28.3%，实测为 56.0%、19.0%、8.7%，Brier 分数为 0.330、0.350、0.303（表 S16）。')
h1(d, '3.8 全样本评估')
para(d, '在全部解析样本上，Qwen4 的 AUC 为高血压 0.737（95% CI 0.723–0.750）、糖尿病 0.737（0.719–0.755）、抑郁 0.657（0.633–0.682），logistic 回归为 0.767、0.792、0.701，其余训练模型为 0.749–0.761、0.781–0.791、0.663–0.698（表 S20）。全样本下 Qwen4 在三个结局上都低于 logistic 回归（差值 0.030、0.055、0.044；DeLong 检验 p 均 <0.001；表 S21），而 300 人测试集在高血压和糖尿病上无法区分两者。测试集的点估计（0.748、0.771、0.664）与全样本值相差不到 0.035，可见此前的阴性结果是检验效能不足，而不是模式不同。加权 AUC 的排序相同：Qwen4 为 0.747、0.764、0.639，logistic 回归为 0.780、0.812、0.681，加权 AUC 的配对差值（Qwen4 减 logistic）为 −0.034（95% CI −0.044 至 −0.023）、−0.048（−0.063 至 −0.032）、−0.042（−0.064 至 −0.020），区间来自平衡重复复制（64 次重复；表 S20）。0.5 阈值下平衡准确率 Qwen4 为 0.681、0.639、0.595，logistic 回归为 0.702、0.552、0.505；Qwen4 判阳率为 61.4%、25.8%、16.7%，实测为 55.0%、16.2%、12.5%。')
h1(d, '4 讨论')
para(d, '在三个 NHANES 结局上，开源 LLM 零样本作答没有超过用同样 8 个特征训练的模型。差距的大小取决于结局和模型。在 300 人测试集上使用连续 token 概率评分时，Qwen4 与 logistic 回归的 AUC 差值置信区间在高血压和糖尿病上包含 0，在抑郁上不包含 0；Muse 在高血压上低于 logistic 回归，糖尿病和抑郁的置信区间包含 0。只对 Yes/No 答案评分的比较无法区分这些情形，因为二分类答案的 AUC 等于其平衡准确率。这与 COVID-19 死亡率预测中经典机器学习在高维表格数据上优于 LLM 的结果一致 [14]，也与 LLM 在表格临床任务上对提示词措辞敏感的报告一致 [15]。')
para(d, '把比较放到全部解析样本上重做，解决了 300 人测试集留下的歧义。Qwen4 在三个结局上都低于 logistic 回归，但绝对差值不大（0.030、0.055、0.044），测试集估计与全样本值相差不到 0.035。实际含义没有变：35B 的零样本 LLM 在 8 个调查变量上接近训练好的 logistic 模型，但没有追平，差距在糖尿病和抑郁上最大。')
para(d, '校准分析区分了两类错误。Qwen4 在三个结局上都高估阳性，糖尿病（平均预测概率 0.255 对实测 0.163）和抑郁（0.217 对 0.127）最明显。在独立校准集上拟合的 Platt 缩放使 Brier 分数分别降低 0.054、0.057、0.091，并使平均预测概率接近实测患病率，而 AUC 保持不变。因此校准修正的是预测风险的水平，不是受访者的排序。实践中，LLM 评分可以借助少量带标签的校准样本转成可用的概率，但无法借此获得判别力更好的模型。')
para(d, '0.5 这个默认阈值会让训练模型在低患病率结局上显得比实际更差。logistic 回归在糖尿病和抑郁上 AUC 较高，但在 0.5 阈值下几乎不判阳性，因为患病率低且模型未针对平衡调整。Qwen4 在同一阈值下不那么保守。阈值在训练集上选取后，logistic 回归的平衡准确率在糖尿病升至 0.726、抑郁升至 0.704；Qwen4 用校准集阈值后平衡准确率变化很小（0.682 和 0.608）。公平比较 LLM 与训练模型，需要同时报告 AUC、校准和依赖阈值的指标。')
para(d, '提示词措辞对预测阳性率的影响，远大于对 AUC 的影响。加入结局定义使高血压阳性率从 64.0% 升至 86.0%，抑郁从 20.3% 升至 50.3%，AUC 分别变化 +0.001 和 +0.036。少样本提示使抑郁 AUC 升至 0.741，但使糖尿病 AUC 降至 0.735。没有一种提示格式能让 LLM 在三个结局上都超过 logistic 回归。只报告一种提示的研究应同时报告提示原文和预测阳性率。')
para(d, '年龄亚组的失真最明显。61–80 岁组中，几乎所有人都被判为高血压（Qwen4 88.3%、Muse 98.5%，实测 73.7%），Muse 将 55.7% 判为糖尿病，实测 23.0%。该年龄组在测试集中有 122–137 人，亚组估计不精确，但方向与总体阳性率偏倚一致。')
para(d, '敏感性分析进一步划定了这些结论的适用范围。糖尿病预测变量加回 HbA1c 后，Qwen4 的 AUC 从 0.772 升至 0.941，Muse 从 0.746 升至 0.813，logistic 回归从 0.799 升至 0.952，说明提供该变量时模型会利用它，主分析并非靠对 LLM 隐瞒信息制造差距；该分析同时作为结局泄漏的阳性对照；模型排序没有改变。Muse 在加入 HbA1c 后从明显高估（Brier 0.301）变为接近训练模型（0.041），Qwen4 仍然过度自信，可见 LLM 如何把一项实验室数值映射成概率，并不只取决于该数值本身。少样本示例的选择使预测阳性率最多变动 32 个百分点，而 AUC 仅变动 0.015–0.039；抑郁在三组示例下有四分之一的受访者得到不同回答。两个 8B 模型在三个结局上的 AUC 都低于 30–35B 模型。模型规模可能有影响，但三个模型不足以证明单调关系。')
para(d, '本研究存在局限。每个结局只在一次 300 人测试集上评估，亚组估计不精确，置信区间不反映跨划分的变异。仅考察四个开源模型（两个大模型、两个 8B 模型）、三种量化（UD-IQ4_XS、UD-Q3_K_XL、Q4_K_M）和零样本提示；微调、检索相似画像以及更大的闭源模型可能有不同表现。校准集每个结局 300 人、从训练集抽取，更大的校准样本会更稳定。8 个特征选为可写成短文本且不含结局成分；更丰富的画像（如实验室指标组套和用药清单）未测试。HbA1c 敏感性分析仅限 292 名有 HbA1c 的测试对象，未在 2017–2018 样本中重复；8B 模型只接受基础提示；少样本稳定性分析用了三组示例。全样本评估只做了 Qwen4，未做 Muse。两个 LLM 的训练数据截止日期未披露，无法排除预训练阶段接触过 NHANES 2021–2023；若有接触，只会对 LLM 有利，不改变比较方向。DeLong 检验和 bootstrap 区间把测试集视为简单随机样本。在 300 人测试集上，加权 AUC 使用 WTMEC2YR 但未做设计基础方差估计，因此描述的是测试样本而非美国人群；全样本分析另用平衡重复复制给出区间。NHANES 是横断面调查，本分析不做因果推断。')
para(d, '外部样本也有局限。它来自不同周期，血压采用听诊法测量，用药问题也不同，因此测量差异与人群差异无法分开。外部测试集中糖尿病和抑郁的阳性人数只有 57 和 26 人，且未在外部数据上重新校准任何模型。')
h1(d, '5 结论')
para(d, '开源 LLM 能根据简短文本画像对个体 NHANES 结局给出可用的零样本预测；使用连续 token 概率评分时，Qwen4-35B 的 AUC 比 logistic 回归低 0.03–0.06（全样本）。抑郁以及 Muse 在高血压上的判别力更低，阳性率存在失准，校准改善了 Brier 分数但没有改善判别力。对结构化调查数据的个体预测，训练好的模型仍是合适的默认选择；LLM 评分在作为概率解读之前需要一个带标签的校准样本。')

h1(d, '声明')
para(d, '伦理审批：NHANES 方案经美国国家卫生统计中心研究伦理审查委员会批准，数据公开且已去标识化。本二次分析使用公开数据，无需额外伦理审查。', indent=False)
para(d, '数据可用性：NHANES 2021–2023 数据可从美国国家卫生统计中心获取（https://wwwn.cdc.gov/nchs/nhanes/）。分析数据集、测试集、逐例模型输出、校准样本输出和派生表格可向通讯作者合理索取。', indent=False)
para(d, '代码可用性：Python 3.12（pandas 2.3、scikit-learn 1.9、XGBoost 3.4、LightGBM 4.7）；R 4.6.1（ggplot2 4.0.3）。分析脚本和提示词模板可向通讯作者合理索取。', indent=False)
para(d, '方案与注册：本分析未单独制定方案，也未进行注册。', indent=False)
para(d, '基金：本研究未获得任何公共、商业或非营利机构的专项资助。', indent=False)
para(d, '利益冲突：作者声明无竞争性利益。', indent=False)
para(d, '作者贡献：闫锦路为唯一作者及通讯作者，提出研究问题，指导分析，审阅全部结果并撰写论文。', indent=False)
para(d, 'AI 披露：本研究使用 AI 工具（DeepSeek）辅助设计分析、编写分析与绘图代码、起草和修改论文。全部输出、数字和参考文献均由作者核对，作者对本文内容负全部责任。', indent=False)

h1(d, '参考文献')
refs = [
 'Language models as blind estimators of real-world health data. arXiv:2612.02538 (2026).',
 'Grushina, D., Kuvshinova, K., Kostromina, A., Temirkhanov, A., Mitrovic, M., and Simakov, D. (2026). Do you even need more data? Rethinking LLM deployment for label-scarce tabular classification with TabLens. arXiv:2605.24417.',
 'Lundberg, S. M. and Lee, S.-I. (2017). A unified approach to interpreting model predictions. Advances in Neural Information Processing Systems 30, 4765–4774. arXiv:1705.07874.',
 'Lundberg, S. M., Erion, G., Chen, H., et al. (2020). From local explanations to global understanding with explainable AI for trees. Nature Machine Intelligence, 2, 56–67. https://doi.org/10.1038/s42256-019-0138-9',
 'Kim, S., Park, S., and Ryu, Y. (2026). Survey-weighted explainable gradient boosting for regional disparities in PHQ-9-defined depression in Korea: 2024 Korea Community Health Survey. Asian Nursing Research. https://doi.org/10.1016/j.anr.2026.10.004',
 'He, Y. and Ge, H. (2026). Service-access factors add predictive information for lifetime HIV testing among United States adults: a survey-weighted explainable machine-learning study. Frontiers in Public Health, 14, 1954519. https://doi.org/10.3389/fpubh.2026.1954519',
 'Li, S., He, J., Li, F., Jin, C., and Tian, H. (2026). Who is more likely to receive up-to-date lung cancer screening? Identifying key barriers using principal component analysis and SHAP modeling: a weighted cross-sectional analysis of the 2024 BRFSS. Frontiers in Public Health, 14, 1803742. https://doi.org/10.3389/fpubh.2026.1803742',
 'MacNell, N., Feinstein, L., Wilkerson, J., et al. (2023). Implementing machine learning methods with complex survey data: lessons learned on the impacts of accounting sampling weights in gradient boosting. PLOS ONE, 18(1), e0280387. https://doi.org/10.1371/journal.pone.0280387',
 'Dagdoug, M. and Haziza, D. (2026). Machine learning methods for finite-population parameter estimation in survey sampling. Annual Review of Statistics and Its Application. https://doi.org/10.1146/annurev-statistics-042925-080439',
 'National Center for Health Statistics. National Health and Nutrition Examination Survey, 2021–2023. https://wwwn.cdc.gov/nchs/nhanes/',
 'Collins, G. S., Moons, K. G. M., Dhiman, P., et al. (2024). TRIPOD+AI statement: updated guidance for reporting clinical prediction models that use regression or machine learning methods. BMJ, 385, e078378. https://doi.org/10.1136/bmj-2023-078378',
 'Gallifant, J., Afshar, M., Ameen, S., et al. (2025). The TRIPOD-LLM reporting guideline for studies using large language models. Nature Medicine, 31, 60–69. https://doi.org/10.1038/s41591-024-03425-5',
 'Jiang, L. Y., Liu, X. C., Nejatian, N. P., et al. (2023). Health system-scale language models are all-purpose prediction engines. Nature, 619, 357–362. https://doi.org/10.1038/s41586-023-06160-y',
 'Ghaffarzadeh-Esfahani, M., Ghaffarzadeh-Esfahani, M., Salahi-Niri, A., et al. (2025). Large language models versus classical machine learning performance in COVID-19 mortality prediction using high-dimensional tabular data. Scientific Reports, 15, 42712. https://doi.org/10.1038/s41598-025-26705-7',
 'Kuo, J.-R., Chen, G.-Y., Yap, X.-H. V., et al. (2026). Prompt-sensitive decision behavior of large language models in intensive care unit mortality prediction. Journal of Medical Internet Research, 28, e29701. https://doi.org/10.2196/29701',
 'Hager, P., Jungmann, F., Holland, R., et al. (2024). Evaluation and mitigation of the limitations of large language models in clinical decision-making. Nature Medicine, 30, 2613–2622. https://doi.org/10.1038/s41591-024-03097-1',
 'Wornow, M., Xu, Y., Thapa, R., et al. (2023). The shaky foundations of large language models and foundation models for electronic health records. npj Digital Medicine, 6, 135. https://doi.org/10.1038/s41746-023-00879-8',
 'Hegselmann, S., Buendia, A., Lang, H., Agrawal, M., Jiang, X., and Sontag, D. (2023). TabLLM: few-shot classification of tabular data with large language models. arXiv:2210.10723.',
 'Kearney, S., Yang, S., Wen, Z., et al. (2025). Enabling few-shot Alzheimer\'s disease diagnosis on biomarker data with tabular LLMs. Proceedings of ACM BCB 2025, pp. 1–10. https://doi.org/10.1145/3765612.3767229',
]
for i, r in enumerate(refs, 1):
    p = d.add_paragraph(); p.paragraph_format.left_indent = Cm(0.75); p.paragraph_format.first_line_indent = Cm(-0.75)
    p.paragraph_format.space_after = Pt(3); set_run(p.add_run(f'[{i}] {r}'), 9.5)

d.add_page_break(); h1(d, '表')
table(d, T1, '表 1. NHANES 2021–2023 分析样本的加权特征。', '注：数值为使用体格检查权重 WTMEC2YR 的加权均数或百分比。样本已排除 8 个特征或结局缺失者。当前吸烟：每天或有时吸烟（SMQ040 = 1 或 2）。')
table(d, T2, '表 2. 300 人测试集上的判别力与分类指标。', '注：LLM 的 AUC、加权 AUC、Brier 分数使用连续 token 概率评分，训练模型使用预测概率；准确率、平衡准确率、敏感度、特异度和 MCC 使用 0.5 阈值。实测患病率：高血压 55.0%、糖尿病 16.3%、抑郁 12.7%。', fs=7.2)
table(d, T3, '表 3. Qwen4-35B 在同一测试集上的提示词敏感性。', '注：定义提示包含结局判定标准；少样本提示包含训练集中的 4 个带标签画像。', fs=7.6)
table(d, T4, '表 4. AUC 及 bootstrap 95% 置信区间与 AUC 差值。', '注：置信区间来自对 300 人测试集的 2,000 次 bootstrap 重抽样；差值使用同一批重抽样。Qwen4 为基础提示；Muse 为推理低强度。', fs=7.2)
table(d, T5, '表 5. Qwen4-35B 基础提示评分的独立校准。', '注：Platt 缩放在从训练集抽取的独立 300 人校准集上拟合，应用于测试集。变换为单调，AUC 不变。作为对照，logistic 回归的 Brier 分数为 0.192、0.114、0.101。')
table(d, T6, '表 6. 按年龄组的预测阳性率与平衡准确率。', '注：实测阳性为该年龄组测试集中患该结局的比例。平衡准确率使用 0.5 阈值。', fs=7.6)

d.add_page_break(); h1(d, '图')
figure(d, os.path.join(BASE, "figures_v4", "Figure1_auc_comparison_preview.png"), '图 1. logistic 回归、Qwen4-35B（基础提示）和 Muse-30B（推理，低强度）在三个 NHANES 结局上的 AUC 及 95% bootstrap 置信区间。误差棒来自对 300 人测试集的 2,000 次 bootstrap 重抽样；每个估计旁的数字为 AUC 值。')
figure(d, os.path.join(BASE, "figures_v4", "Figure2_prompt_sensitivity_preview.png"), '图 2. Qwen4-35B 的提示词敏感性。（A）基础、定义和少样本提示下的 AUC；（B）判为阳性的比例；虚线为各结局的实测患病率。')
figure(d, os.path.join(BASE, "figures_v4", "Figure3_calibration_preview.png"), '图 3. logistic 回归、原始 Qwen4-35B 评分和独立 Platt 校准后 Qwen4-35B 评分的校准曲线（预测概率五分位）。对角线为完全校准。')
figure(d, os.path.join(BASE, "figures_v4", "Figure4_positive_rate_preview.png"), '图 4. Qwen4-35B（基础）和 Muse-30B（推理）的预测阳性率与测试集实测患病率；标签为与实测患病率之差（百分点）。')
figure(d, os.path.join(BASE, "figures_v4", "Figure5_age_subgroup_preview.png"), '图 5. 各年龄组 Qwen4-35B 和 Muse-30B 的预测阳性率与实测患病率。')
figure(d, os.path.join(BASE, "figures_v4", "Figure6_decision_curve_preview.png"), '图 6. logistic 回归、Qwen4-35B（原始与 Platt 校准）和 Muse-30B 的决策曲线。')
figure(d, os.path.join(BASE, "figures_v4", "Figure7_subgroup_forest_preview.png"), '图 7. 按性别和教育的平衡准确率及 95% bootstrap 置信区间（Qwen4-35B 与 Muse-30B）。')

h1(d, '附录 A. 提示词模板')
para(d, '基础提示（Qwen4 与 Muse）：“You are a health survey assistant. Based on the respondent profile below, predict whether this person has {hypertension | diabetes | depression}. Reply with exactly one word: Yes or No. Age: … Sex: … Race/ethnicity: … Education: … Income-to-poverty ratio: … BMI: … Waist circumference: … cm Current smoker: … Answer:”', indent=False)
para(d, '定义提示（Qwen4）：在基础提示后加入“Use the following definition: {a mean systolic blood pressure of 130 mmHg or higher, or a mean diastolic blood pressure of 80 mmHg or higher, or current use of antihypertensive medication | HbA1c of 6.5% or higher, or a self-reported diagnosis of diabetes | a Patient Health Questionnaire-9 (PHQ-9) score of 10 or higher}.”', indent=False)
para(d, '少样本提示（Qwen4）：在基础提示前加入训练集中的 4 个带标签画像（2 阳 2 阴），每个后接“Answer: Yes”或“Answer: No”。', indent=False)
para(d, '模型参数：Qwen4-35B-A3B：关闭思考，温度 0，最多 4 个 token，请求 top-10 对数概率。Muse-Glimmer-1.5-30B：推理强度低，温度 0，最多 600 个 token（空回答时以 900 重跑），请求 top-20 对数概率，仅对最终答案评分。', indent=False)

d.save(os.path.join(PKG, "中文稿_LLM零样本预测NHANES.docx"))
print("chinese v2 saved")

