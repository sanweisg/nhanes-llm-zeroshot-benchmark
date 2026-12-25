# -*- coding: utf-8 -*-
EN_EXT_METHODS = [
"h2(d, '2.5 External validation')",
"para(d, 'NHANES 2017–2018 (cycle J; files DEMO_J, BPX_J, BMX_J, GHB_J, DIQ_J, DPQ_J, BPQ_J and SMQ_J) served as an external validation sample. Outcomes and the eight features were defined as in Section 2.1, with two changes forced by the cycle: blood pressure came from the auscultatory readings (BPX_J, mean of up to three readings) instead of oscillometric readings, and antihypertensive use was BPQ050A = 1. For each outcome, 300 respondents were drawn at random, stratified by the outcome (seed 42). The four trained models fitted on the 2021–2023 training set were applied unchanged, and Qwen4-35B answered the basic prompt zero-shot; no model was refitted on the 2017–2018 data. AUC 95% CIs came from 2,000 bootstrap resamples, and AUC differences from the DeLong test.')",
]
EN_EXT_RESULTS = [
"h2(d, '3.7 External validation')",
"para(d, 'The 2017–2018 test sets contained 168, 57 and 26 positive respondents for hypertension, diabetes and depression. Logistic regression reached AUC 0.801, 0.740 and 0.712, and the other trained models 0.663–0.792. Qwen4 reached 0.756 (95% CI 0.698–0.811), 0.651 (0.577–0.724) and 0.646 (0.527–0.763); DeLong p values against logistic regression were 0.006, <0.001 and 0.159. Qwen4 classified 61.3%, 28.0% and 20.3% of respondents positive against observed 56.0%, 19.0% and 8.7%, with Brier scores 0.254, 0.264 and 0.176 (Table S16). The pattern from the development cycle held: Qwen4 was below logistic regression for hypertension and diabetes and close to it for depression.')",
]
EN_EXT_LIMIT = [
"para(d, 'The external sample also has limits. It comes from a different cycle, in which blood pressure was measured auscultatorily and the medication question differed, so measurement differences cannot be separated from population differences. The external test sets contained only 57 and 26 positive respondents for diabetes and depression, and no model was recalibrated on the external data.')",
]
EN_ABS = ("The two 8B models reached AUC 0.618–0.723, below both larger models.",
          "The two 8B models reached AUC 0.618–0.723, below both larger models. In NHANES 2017–2018, Qwen4 reached AUC 0.756, 0.651 and 0.646 against 0.801, 0.740 and 0.712 for logistic regression.")

ZH_EXT_METHODS = [
"h1(d, '2.5 外部验证')",
"para(d, 'NHANES 2017–2018（J 周期；文件 DEMO_J、BPX_J、BMX_J、GHB_J、DIQ_J、DPQ_J、BPQ_J、SMQ_J）作为外部验证样本。结局和 8 个特征的定义与 2.1 节相同，只有两处因周期不同而调整：血压取自听诊法读数（BPX_J，最多三次读数均值），而非示波法读数；降压药使用为 BPQ050A = 1。每个结局按结局分层随机抽取 300 人（种子 42）。在 2021–2023 训练集上拟合的四个模型原样应用，Qwen4-35B 用基础提示零样本作答；未在 2017–2018 数据上重新拟合任何模型。AUC 的 95% 置信区间来自 2,000 次 bootstrap 重抽样，AUC 差值用 DeLong 检验。')",
]
ZH_EXT_RESULTS = [
"h1(d, '3.7 外部验证')",
"para(d, '2017–2018 测试集中，高血压、糖尿病、抑郁的阳性人数分别为 168、57、26。logistic 回归的 AUC 为 0.801、0.740、0.712，其余训练模型为 0.663–0.792。Qwen4 为 0.756（95% CI 0.698–0.811）、0.651（0.577–0.724）、0.646（0.527–0.763）；与 logistic 回归的 DeLong 检验 p 值为 0.006、<0.001、0.159。Qwen4 判阳率为 61.3%、28.0%、20.3%，实测为 56.0%、19.0%、8.7%，Brier 分数为 0.254、0.264、0.176（表 S16）。开发周期的模式在外部队列中保持不变：高血压和糖尿病上 Qwen4 低于 logistic 回归，抑郁上接近。')",
]
ZH_EXT_LIMIT = [
"para(d, '外部样本也有局限。它来自不同周期，血压采用听诊法测量，用药问题也不同，因此测量差异与人群差异无法分开。外部测试集中糖尿病和抑郁的阳性人数只有 57 和 26 人，且未在外部数据上重新校准任何模型。')",
]
ZH_ABS = ("两个 8B 模型的 AUC 为 0.618–0.723，低于两个较大模型。",
          "两个 8B 模型的 AUC 为 0.618–0.723，低于两个较大模型。在 NHANES 2017–2018 中，Qwen4 的 AUC 为 0.756、0.651、0.646，logistic 回归为 0.801、0.740、0.712。")

def insert_after(path, anchor, block):
    s = open(path, encoding='utf-8').read().split('\n')
    out = []; done = False
    for line in s:
        out.append(line)
        if not done and anchor in line:
            out.extend(block); done = True
    open(path, 'w', encoding='utf-8').write('\n'.join(out))
    print(path, 'inserted', done)

def insert_before(path, anchor, block):
    s = open(path, encoding='utf-8').read().split('\n')
    out = []; done = False
    for line in s:
        if not done and anchor in line:
            out.extend(block); done = True
        out.append(line)
    open(path, 'w', encoding='utf-8').write('\n'.join(out))
    print(path, 'inserted-before', done)

def replace(path, old, new):
    s = open(path, encoding='utf-8').read()
    print(path, 'replace', s.count(old)); s = s.replace(old, new)
    open(path, 'w', encoding='utf-8').write(s)

insert_after('make_manuscript_v2.py', "AUC differences between models were tested with the DeLong test", EN_EXT_METHODS)
insert_before('make_manuscript_v2.py', "h1(d, '4 Discussion')", EN_EXT_RESULTS)
insert_before('make_manuscript_v2.py', "h1(d, 'Declarations')", EN_EXT_LIMIT)
replace('make_manuscript_v2.py', EN_ABS[0], EN_ABS[1])

insert_after('make_manuscript_v2_zh.py', "模型间 AUC 差值用 DeLong 检验", ZH_EXT_METHODS)
insert_before('make_manuscript_v2_zh.py', "h1(d, '4 讨论')", ZH_EXT_RESULTS)
insert_before('make_manuscript_v2_zh.py', "h1(d, '声明')", ZH_EXT_LIMIT)
replace('make_manuscript_v2_zh.py', ZH_ABS[0], ZH_ABS[1])
