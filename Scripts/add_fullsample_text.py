# -*- coding: utf-8 -*-
EN_M = [
"h2(d, '2.6 Full-sample evaluation')",
"para(d, 'Because a single 300-person test set limits precision, the main comparison was repeated on the full analytic samples. Qwen4-35B answered the basic prompt for every respondent (4,963, 5,005 and 4,440 for the three outcomes). The four trained models were evaluated by five-fold stratified cross-validation on the same samples: each respondent received an out-of-fold predicted probability, with the same features and hyperparameters as in Section 2.2. AUC 95% CIs came from 1,000 bootstrap resamples. Survey-weighted AUC was accompanied by a 95% CI from balanced repeated replication (64 replicates, Fay coefficient 0.5) using the survey strata and PSU variables (SDMVSTRA, SDMVPSU), so that the design-based uncertainty of the weighted estimate is reported rather than assumed. AUC differences were tested with the DeLong test.')",
]
EN_R = [
"h2(d, '3.8 Full-sample evaluation')",
"para(d, 'On the full analytic samples, Qwen4 reached AUC 0.739 (95% CI 0.725–0.752) for hypertension, 0.735 (0.718–0.753) for diabetes and 0.657 (0.633–0.682) for depression, against 0.767, 0.792 and 0.701 for logistic regression; the other trained models reached 0.749–0.761, 0.781–0.791 and 0.663–0.698 (Table S20). With the full samples Qwen4 was below logistic regression for every outcome (differences 0.028, 0.057 and 0.044; DeLong p < 0.001 for each; Table S21), whereas the 300-person test sets could not separate the two models for hypertension and diabetes. The test-set point estimates (0.752, 0.760, 0.664) were close to the full-sample values, so the earlier null result reflected limited power rather than a different pattern. Survey-weighted AUC gave the same ordering: 0.749, 0.764 and 0.639 for Qwen4 against 0.780, 0.812 and 0.681 for logistic regression, with non-overlapping 95% intervals from balanced repeated replication (Table S20). Balanced accuracy at 0.5 was 0.684, 0.636 and 0.595 for Qwen4 and 0.702, 0.552 and 0.505 for logistic regression; Qwen4 classified 58.3%, 25.1% and 16.6% of respondents positive against observed 55.0%, 16.2% and 12.5%.')",
]
EN_D = [
"para(d, 'Repeating the comparison on the full analytic samples resolved the ambiguity of the 300-person test sets. Qwen4 was below logistic regression for all three outcomes, but the absolute differences were small (0.028, 0.057 and 0.044) and the test-set estimates were within 0.015 of the full-sample values. The practical reading is unchanged: a 35B zero-shot LLM comes close to, but does not match, a trained logistic model on eight survey variables, and the shortfall is largest for diabetes and depression.')",
]
ZH_M = [
"h1(d, '2.6 全样本评估')",
"para(d, '由于单次 300 人测试集精度有限，主比较另在全部解析样本上重复一次。Qwen4-35B 对每名受访者回答基础提示（三个结局分别为 4,963、5,005、4,440 人）。四个训练模型在同一批样本上用五折分层交叉验证评估：每名受访者得到一个折外预测概率，特征和超参数与 2.2 节相同。AUC 的 95% 置信区间来自 1,000 次 bootstrap 重抽样。加权 AUC 另用平衡重复复制（64 次重复，Fay 系数 0.5，使用分层与 PSU 变量 SDMVSTRA、SDMVPSU）给出 95% 置信区间，以报告加权估计的设计基础不确定性，而不是假设其为零。AUC 差值用 DeLong 检验。')",
]
ZH_R = [
"h1(d, '3.8 全样本评估')",
"para(d, '在全部解析样本上，Qwen4 的 AUC 为高血压 0.739（95% CI 0.725–0.752）、糖尿病 0.735（0.718–0.753）、抑郁 0.657（0.633–0.682），logistic 回归为 0.767、0.792、0.701，其余训练模型为 0.749–0.761、0.781–0.791、0.663–0.698（表 S20）。全样本下 Qwen4 在三个结局上都低于 logistic 回归（差值 0.028、0.057、0.044；DeLong 检验 p 均 <0.001；表 S21），而 300 人测试集在高血压和糖尿病上无法区分两者。测试集的点估计（0.752、0.760、0.664）与全样本值相差不到 0.015，可见此前的阴性结果是检验效能不足，而不是模式不同。加权 AUC 的排序相同：Qwen4 为 0.749、0.764、0.639，logistic 回归为 0.780、0.812、0.681，平衡重复复制的 95% 置信区间不重叠（表 S20）。0.5 阈值下平衡准确率 Qwen4 为 0.684、0.636、0.595，logistic 回归为 0.702、0.552、0.505；Qwen4 判阳率为 58.3%、25.1%、16.6%，实测为 55.0%、16.2%、12.5%。')",
]
ZH_D = [
"para(d, '把比较放到全部解析样本上重做，解决了 300 人测试集留下的歧义。Qwen4 在三个结局上都低于 logistic 回归，但绝对差值不大（0.028、0.057、0.044），测试集估计与全样本值相差不到 0.015。实际含义没有变：35B 的零样本 LLM 在 8 个调查变量上接近训练好的 logistic 模型，但没有追平，差距在糖尿病和抑郁上最大。')",
]

def ins_before(path, anchor, block):
    s = open(path, encoding='utf-8').read().split('\n')
    out = []; done = False
    for line in s:
        if not done and anchor in line:
            out.extend(block); done = True
        out.append(line)
    open(path, 'w', encoding='utf-8').write('\n'.join(out))
    print(path, 'before', done)

def ins_after(path, anchor, block):
    s = open(path, encoding='utf-8').read().split('\n')
    out = []; done = False
    for line in s:
        out.append(line)
        if not done and anchor in line:
            out.extend(block); done = True
    open(path, 'w', encoding='utf-8').write('\n'.join(out))
    print(path, 'after', done)

ins_before('make_manuscript_v2.py', "h1(d, '3 Results')", EN_M)
ins_before('make_manuscript_v2.py', "h1(d, '4 Discussion')", EN_R)
ins_after('make_manuscript_v2.py', "para(d, 'In three NHANES outcomes, open-source LLMs answering zero-shot did not outperform", EN_D)

ins_before('make_manuscript_v2_zh.py', "h1(d, '3 结果')", ZH_M)
ins_before('make_manuscript_v2_zh.py', "h1(d, '4 讨论')", ZH_R)
ins_after('make_manuscript_v2_zh.py', "para(d, '在三个 NHANES 结局上，开源 LLM 零样本作答没有超过", ZH_D)
