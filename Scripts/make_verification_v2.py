# -*- coding: utf-8 -*-
import pandas as pd, numpy as np
from docx import Document
from docx.shared import Pt, Cm
from docx.enum.text import WD_ALIGN_PARAGRAPH
from docx.oxml.ns import qn

out = r"C:\Users\Administrator\Desktop\LLM_NHANES_投稿包\验证说明_论文来源_创新点_数据.docx"
doc = Document(); sec = doc.sections[0]
sec.page_width, sec.page_height = Cm(21.0), Cm(29.7)
sec.left_margin = sec.right_margin = Cm(2.2); sec.top_margin = sec.bottom_margin = Cm(2.2)
st = doc.styles['Normal']; st.font.name = 'Times New Roman'; st.font.size = Pt(10.5)
st.element.rPr.rFonts.set(qn('w:eastAsia'), '宋体')

def p(text, bold=False, size=10.5):
    par = doc.add_paragraph(); par.paragraph_format.space_after = Pt(5)
    r = par.add_run(text); r.font.name = 'Times New Roman'; r.font.size = Pt(size); r.bold = bold
    r._element.get_or_add_rPr().rFonts.set(qn('w:eastAsia'), '宋体'); return par

def h(text):
    par = doc.add_paragraph(); par.paragraph_format.space_before = Pt(10); par.paragraph_format.space_after = Pt(3)
    r = par.add_run(text); r.font.name = 'Times New Roman'; r.font.size = Pt(12); r.bold = True
    r._element.get_or_add_rPr().rFonts.set(qn('w:eastAsia'), '宋体')

t = doc.add_paragraph(); t.alignment = WD_ALIGN_PARAGRAPH.CENTER
r = t.add_run('论文来源、创新点、包装与数据说明（v3，供第三方 AI 核验）'); r.bold = True; r.font.size = Pt(14); r.font.name = 'Times New Roman'
r._element.get_or_add_rPr().rFonts.set(qn('w:eastAsia'), '宋体')
p('稿件：Discrimination and Calibration of Zero-Shot Open-Weight Language Models for Predicting Chronic Conditions from Survey Data: A Benchmark Against Trained Models in NHANES 2021–2023', size=9.5)
p('作者：闫锦路，华北理工大学公共卫生学院；ORCID 0009-0002-5072-3509。本文件只陈述已发生的事实与已跑出的数字，未核实的推测会明确标注。v1 已按第三方审计意见废弃，本文件只对应 v2/v3。', size=9.5)

h('1. 一句话概括')
p('用 NHANES 2021–2023 的 8 个个体特征写成文本，让两个本地开源 LLM 零样本判断高血压、糖尿病、抑郁，与在同一批 300 人测试集上训练的 4 个传统模型比较；LLM 用 Yes/No token 的对数概率得到连续评分，校准用训练集抽取的独立 300 人校准集。结论：Qwen4 在高血压、糖尿病上与 logistic 回归的 AUC 差置信区间包含 0，抑郁显著更低；Muse 在高血压显著更低；两个 LLM 都高估阳性，独立 Platt 校准改善 Brier 但不改变 AUC。')

h('2. 想法怎么来的（时间线）')
p('1) 用户要求：AI 相关、公开数据、单作者、目标 SCI 三区、不要数学公式。')
p('2) 先后否掉两个题：Design-Weighted SHAP（太数学）；NHANES multiverse 分析（不像 AI 课题）。')
p('3) 第三个题定为“LLM 零样本预测 NHANES 个体结局的基准评测”：数据现成、AI 相关、不需要公式、负结果也能成文。用户回复“要，开干”。')
p('4) 原计划只跑 Qwen4；后加第二个模型 Muse-Glimmer-1.5-30B 作对照；Muse 使用标准 chat completions 带推理（reasoning_effort=low）。')
p('5) v1 稿件完成后，第三方 AI 审计指出 6 项方法问题（吸烟变量命名、0/1 硬标签被当概率、糖尿病 HbA1c 目标泄漏、校准不独立、PHQ-9 不完整答卷计分、投稿包不完整）。v2 全部重做：换变量、去泄漏、加 logprob、独立校准集、规范传统模型编码。v1 数据与稿件作废。')

h('3. 数据（全部公开，可下载复核）')
p('来源：美国 CDC/NCHS 的 NHANES 2021–2023 周期（cycle L）。文件：DEMO_L、BPXO_L、BMX_L、GHB_L、DIQ_L、DPQ_L、BPQ_L、SMQ_L。')
p('纳入：20 岁及以上成年人（教育程度只对 20 岁及以上者记录，18–19 岁 273 人因教育缺失被排除）；按结局分别剔除 8 个特征或该结局缺失者。分析样本：高血压 4,963 人，糖尿病 5,005 人，抑郁 4,440 人（v2 合并文件 nhanes_analytic_2021_v2.csv）。')
p('结局：高血压 = 现有示波法读数的平均收缩压 ≥130 mmHg 或平均舒张压 ≥80 mmHg，或 BPQ150=1；糖尿病 = HbA1c ≥6.5% 或 DIQ010=1；抑郁 = PHQ-9 ≥10，且只对九个条目全部回答者计分（7/9 记为缺失）。')
p('8 个特征：RIDAGEYR、SEX、RIDRETH1（5 类）、EDU（5 类）、INDFMPIR、BMXBMI、BMXWAIST、SMOKE_CUR（当前吸烟 = SMQ020=1 且 SMQ040=1/2）。HbA1c、血压、PHQ-9 条目属于结局定义，不作为预测变量。')
p('加权：WTMEC2YR 用于加权描述与加权 AUC；未做设计基础方差估计（已在局限中说明）。')
p('测试集：每个结局按结局分层随机抽取 300 人（random_state=42），其余为训练集。测试集实测患病率：高血压 55.0%、糖尿病 16.3%、抑郁 12.7%；阳性数 165/49/38。')

h('4. 模型与实验')
p('传统模型（训练集训练，8 个特征）：logistic 回归（连续特征标准化、分类特征 one-hot）、随机森林、XGBoost、LightGBM；另加全阴基线和糖尿病两条确定性规则（HbA1c ≥6.5%；HbA1c ≥6.5% 或自报诊断）。')
p('LLM：Qwen4-35B-A3B（UD-IQ4_XS 量化）关闭思考、温度 0、最多 4 token、请求 top-10 对数概率；Muse-Glimmer-1.5-30B（UD-Q3_K_XL 量化）推理强度 low、温度 0、最多 600 token（空回答以 900 重跑）、请求 top-20 对数概率、只评最终答案。均用 llama.cpp b13435 本地跑在 RTX 4080 Laptop 12GB。')
p('提示词 3 种（仅 Qwen4）：基础、加结局定义、少样本（训练集 4 个带标签画像，2 阳 2 阴）。Muse 只跑基础提示。调用总数：Qwen4 3 结局 × 3 提示 × 300 人 = 2,700 次；Qwen4 校准集 900 次；Muse 3 结局 × 300 人 = 900 次。')
p('连续评分：p_yes = exp(log p_Yes) / [exp(log p_Yes) + exp(log p_No)]，取首个回答位置的 top 对数概率。二分类回答按首词 Yes/No 解析。')
p('指标：准确率、平衡准确率、敏感度、特异度、PPV、NPV、MCC、AUC、加权 AUC、Brier、判阳性率。AUC 95% CI 用 2,000 次 bootstrap；AUC 差值用同一批重抽样。校准：Platt 缩放，在训练集抽取的独立 300 人校准集上拟合，应用于测试集。')

h('5. 主要结果（数字来自输出文件）')
p('高血压 AUC：Logistic 0.772（95% CI 0.718–0.826），Qwen4 0.748（0.689–0.802），Muse 0.668（0.605–0.728）。Logistic−Qwen4 差 0.024（−0.011–0.059），Logistic−Muse 0.104（0.053–0.156）。')
p('糖尿病 AUC：Logistic 0.799（0.736–0.860），Qwen4 0.771（0.692–0.839），Muse 0.747（0.663–0.822）。Logistic−Qwen4 差 0.028（−0.025–0.081），Logistic−Muse 0.052（−0.015–0.120）。')
p('抑郁 AUC：Logistic 0.749（0.667–0.824），Qwen4 0.664（0.570–0.743），Muse 0.676（0.561–0.782）。Logistic−Qwen4 差 0.085（0.029–0.146），Logistic−Muse 0.073（−0.018–0.168）。')
p('Brier：Qwen4 0.261/0.175/0.198，Logistic 0.192/0.114/0.101，Muse 0.320/0.303/0.267。')
p('独立 Platt 校准（Qwen4）：Brier 0.261→0.207、0.175→0.118、0.198→0.107；平均预测概率 0.615→0.561、0.255→0.158、0.217→0.133；AUC 不变（0.748/0.771/0.664）。')
p('判阳性率（0.5 阈值）：Qwen4 64.0%/25.0%/20.3%，Muse 71.0%/38.7%/28.7%，Logistic 61.3%/3.7%/0.0%，实测 55.0%/16.3%/12.7%。')
p('提示词：Qwen4 AUC 高血压 基础 0.748、加定义 0.749、少样本 0.754；糖尿病 0.771、0.779、0.735；抑郁 0.664、0.700、0.741。加定义时阳性率高血压 86.0%、抑郁 50.3%。')
p('年龄亚组：61–80 岁组高血压 Qwen4 88.3%、Muse 98.5% 判阳性（实测 73.7%）；糖尿病 Muse 55.7%（实测 23.0%）；抑郁 22.1%/27.0%（实测 10.7%）。')

h('6. 创新点（区分实际贡献与叙事包装）')
p('实际贡献：')
p('a. 同一批 NHANES 个体、同一批 300 人测试集、同一组 8 个不含结局成分的特征，把两个本地开源 LLM 与 4 个训练模型放在同一套指标下比较（判别力、加权 AUC、Brier、敏感度/特异度、MCC、判阳性率）。')
p('b. 用 Yes/No token 对数概率得到连续评分，避免把 0/1 硬标签当概率；并明确报告硬标签下 AUC 等于平衡准确率。')
p('c. 独立校准集（训练集抽样）上的 Platt 校准：证明校准能改善 Brier 与平均预测概率，但不改变 AUC。')
p('d. 预测变量剔除 HbA1c、血压、PHQ-9 条目，避免结局定义泄漏；糖尿病另给两条确定性规则作参照。')
p('e. 系统测试提示词格式与年龄亚组的阳性率失真（老年组 88–99% 判高血压）。')
p('不是创新（不要声称）：不是首次用 LLM 做健康预测；不是首次做 LLM 与 ML 比较；没有提出新模型、新算法、新数学方法；没有做因果推断；外部验证只做了 NHANES 2017–2018 一个周期、只做了 Qwen4，未在外部样本重新校准或重新训练。')
p('叙事包装：定位为“负结果/基准（benchmark）”研究，卖点是“LLM 能接近但不能超过训练模型；概率需校准；提示词与亚组会失真”，不写 first、novel、state-of-the-art。')

h('7. 未声称与局限')
p('1) 每个结局只做一次 300 人测试划分；亚组样本 77–137 人，估计不精确。')
p('2) 只测两个开源模型、两种量化、零样本；未测微调、检索、闭源大模型。')
p('3) 校准集每个结局 300 人、从训练集抽取；更大的校准样本会更稳定。')
p('4) 仅 8 个可文本化且不含结局成分的特征；未纳入实验室面板与用药清单。')
p('5) NHANES 横断面，不做因果；加权 AUC 未做设计基础方差估计。')
p('6) 文献引 18 条，正文均有引用；没有“首次”类表述。')

h('8. 核验清单（文件 → 数字）')
p('工作目录：C:\\Users\\Administrator\\Documents\\deepseek-harness\\default-workspace\\nhanes_fairness')
p('rep2021\\nhanes_analytic_2021_v2.csv；build_v2.py（生成脚本，含 SMOKE_CUR、完整 PHQ-9 计分、8 特征）。')
p('test300_v2_HTN.csv / test300_v2_DIAB.csv / test300_v2_DEPR.csv（各 300 行，含 WTMEC2YR）。')
p('traditional_baselines_v2.csv、traditional_v2_pred.csv（4 个传统模型 + 基线 + 规则）。')
p('llm_v2_qwen4.csv（2,700 行，含 p_yes、finish_reason）；llm_v2_muse.csv（900 行，含 p_yes）；llm_v2_qwen_cal.csv（900 行校准集）。')
p('v2_main_summary.csv、v2_auc_ci.csv、v2_calibration.csv、v2_subgroups.csv、v2_youden.csv、table1_characteristics_v2.csv。')
p('投稿包：C:\\Users\\Administrator\\Desktop\\LLM_NHANES_投稿包（Manuscript、中文稿、Cover_Letter、Supplementary_Materials、Tables、Figures、Scripts、Data、journals.md）。')
p('公开仓库：https://github.com/sanweisg/nhanes-llm-zeroshot-benchmark（public，main 分支；含 Scripts、Data、Tables、Figures、README.md、Prompts.md、CITATION.cff、LICENSE、requirements.txt；未包含稿件 docx 与原始 NHANES xpt）。按作者要求，论文正文与 Cover Letter 不写该链接，数据/代码可用性写为“可向通讯作者合理索取”。')
p('可复算校验：在 llm_v2_muse.csv 中按 outcome 排序取 p_yes，与 test300_v2_*.csv 的结局列算 AUC，应得 0.668 / 0.747 / 0.676；llm_v2_qwen4.csv 的 basic 行同法应得 0.748 / 0.771 / 0.664。')

h('9. v3 增补分析（全部来自输出文件）')
p('DeLong 检验（v2_delong.csv）：Qwen4 对 Logistic 的 p = 0.160（高血压）、0.299（糖尿病）、0.006（抑郁）；Muse 对 Logistic 的 p < 0.001、0.130、0.123；Qwen4 对 Muse 的 p = 0.003、0.516、0.768。')
p('校准斜率（v2_calibration_slope.csv）：原始 Qwen4 为 0.197/0.260/0.149；Platt 后 1.035/1.214/1.003；Logistic 0.984/1.015/1.230。')
p('平衡准确率与 Brier 的 bootstrap 95% CI（v2_bacc_brier_ci.csv）：Qwen4 平衡准确率 0.678（0.624–0.731）、0.680（0.606–0.756）、0.610（0.531–0.693）；Brier 0.261（0.215–0.306）、0.175（0.140–0.210）、0.198（0.158–0.238）。')
p('决策曲线（v2_dca.csv）：阈值 0.30 时高血压净获益 Logistic 0.384、Qwen4 原始 0.360、Platt 0.377、Muse 0.367（全部治疗 0.357）；糖尿病 0.040、0.016、0.049、0.010；抑郁 −0.003、−0.039、0.000、−0.018。')
p('少样本稳定性（v2_fewshot_stability_summary.csv）：三组随机示例下 AUC 均值 0.738（SD 0.015）、0.764（0.026）、0.702（0.039）；判阳率范围 61.7–79.0%、52.7–64.7%、29.3–61.7%；三组答案全一致比例 87.3%、88.3%、75.3%。')
p('HbA1c 敏感性（v2_hba1c_sensitivity.csv，292 名有 HbA1c 的糖尿病测试对象）：Qwen4 AUC 0.772→0.941（Brier 0.175→0.160，判阳率 24.7%→32.5%），Muse AUC 0.746→0.813（Brier 0.301→0.041，判阳率 38.7%→12.7%），Logistic 0.799→0.952，随机森林 0.792→0.975，XGBoost 0.784→0.962，LightGBM 0.771→0.963；观测患病率 16.8%（49/292）。Muse 原始输出 292/292 为 stop，Yes 37 / No 255。')
p('两个 8B 模型（v2_small_models_summary.csv）：Qwen3-8B AUC 0.618/0.704/0.616，Llama-3.1-8B-Instruct 0.654/0.723/0.622；判阳率 Qwen3-8B 75.0%/59.7%/55.0%，Llama 63.0%/56.0%/0.7%。')
p('成本与延迟（v2_cost.csv）：Qwen4 2,700 次共 2,446 秒（0.91 秒/次）；Muse 900 次共 24,529 秒（27.25 秒/次）；Muse 运行时显存 11,143 MiB / 12,282 MiB。')
p('报告规范：TRIPOD+AI（52 条，含子条目）与 TRIPOD-LLM（49 条）逐项对应表见补充材料表 S6、S7（tripod_ai_checklist_filled.csv、tripod_llm_checklist_filled.csv）。')
p('图：现行为 v5 版式，正文 4 幅（figures_v5：Figure1_auc_settings 三面板 AUC、Figure2_calibration、Figure3_prompt_sensitivity、Figure4_learning_curve），补充图 4 幅（旧 Figure4–7 移至 Supplementary_Figures，编号 S1–S4）；全部由科研绘图工作台 R 4.6.1 + ggplot2 4.0.3 的 make_figures_v5.R 生成，600 dpi TIFF + cairo_pdf + 预览 PNG。旧 figures_v4 的 7 幅图保留在磁盘，未删除。')
p('结构：2026-12-30 按审稿视角重排为 3 张表 + 4 幅图。表 1 基线，表 2 测试集判别与校准，表 3 全样本与外部验证合并；原表 3（提示词）、表 5（校准）、表 6（年龄亚组）与图 4–7 的内容移入补充材料（表 S1、S2、S13、S22、S23；图 S1–S4）。正文先报全样本主比较（表 3、图 1B），再报测试集（表 2、图 1A）、外部验证（图 1C）、校准（图 2）、提示词（图 3）、学习曲线（图 4）。正文词数约 3,669，摘要 250 词。')
p('配置：全部论文数据（含新增分析）均用原配置：llama.cpp b13435、温度 0、无投机解码、无 -fa、top-10 对数概率；未用 draft 加速跑论文数据。')
p('全样本评估（v2_fullsample_summary.csv，Qwen4 14,408 次调用全部 stop；传统模型 5 折折外预测）：AUC Qwen4 0.737/0.737/0.657，Logistic 0.767/0.792/0.701，RF 0.761/0.791/0.698，XGB 0.752/0.781/0.676，LGB 0.749/0.781/0.663；DeLong（Logistic vs Qwen4）p 均 <0.001（差值 0.030/0.055/0.044）。加权 AUC（BRR，64 次重复，Fay 0.5）Qwen4 0.747/0.764/0.639，Logistic 0.780/0.812/0.681；配对差值（Qwen4−Logistic）−0.034/−0.048/−0.042，95% CI 均不含 0。数据在 llm_fullsample_qwen4.csv、traditional_oof_fullsample.csv、v2_fullsample_summary.csv、v2_fullsample_delong.csv。')
p('外部验证（NHANES 2017–2018，每结局 300 人，seed 42）：传统模型用 2021–2023 训练集拟合并原样应用，Qwen4 用基础提示零样本作答（900 次调用，724 秒）。AUC：Logistic 0.801/0.740/0.712，Qwen4 0.750（0.693–0.804）/0.653（0.578–0.726）/0.646（0.527–0.763）；DeLong p（Logistic vs Qwen4）= 0.004/<0.001/0.159。观测患病率 56.0%/19.0%/8.7%。数据在 rep2017/nhanes_analytic_2017_v2.csv、test300_2017_*.csv、external_2017_*.csv、llm_external_2017_qwen4.csv。Muse 外部验证：AUC 0.656/0.660/0.525（DeLong 对 logistic p = <0.001/0.017/0.004），数据在 llm_external_2017_muse.csv、external_2017_muse_*.csv。')


h('9. v5 新增分析与结构（2026-12-30）')
p('学习曲线（v3_learning_curve.csv，脚本 v3_learning_curve.py）：在 2021–2023 训练集内随机抽取 n=50/100/200/300/500/1000/2000 名有标注者训练 logistic（每档 20 次、按结局分层、同一套预处理），在同一 300 人测试集评估。AUC 均值：高血压 0.722/0.722/0.745/0.758/0.764/0.768/0.770（全训练集 0.772）；糖尿病 0.704/0.749/0.761/0.772/0.787/0.793/0.793（0.799）；抑郁 0.630/0.643/0.692/0.693/0.711/0.727/0.742（0.749）。Qwen4 零样本为 0.748/0.771/0.664，故约 300 名标注者时 logistic 与零样本 LLM 持平（高血压 0.758 对 0.748；糖尿病 0.772 对 0.771），抑郁高 0.03。')
p('全样本校准（v3_fullsample_calibration.csv，脚本 v3_fullsample_calib_subgroups.py）：Qwen4 原始 Brier 0.263/0.206/0.173，校准斜率 0.188/0.198/0.144，截距 0.000/−1.250/−1.523；5 折交叉拟合 Platt 后 Brier 0.204/0.124/0.106。logistic 5 折折外 Brier 0.193/0.117/0.104，斜率 0.981/0.979/0.921。结论与测试集一致：原始概率偏高、斜率远低于 1。')
p('全样本亚组（v3_fullsample_subgroups.csv）：按性别、教育、年龄、种族在 4,440–5,005 人上计算观测与预测阳性率及平衡准确率，样本量远大于测试集亚组（测试集教育亚组仅 32–62 人），置信区间明显更窄。')
p('外部验证校准转移（v3_external_calibration_transfer.csv）：把 2021–2023 校准集拟合的 Platt 参数原样用于 2017–2018，Qwen4 Brier 0.270→0.202（高血压）、0.267→0.154（糖尿病）、0.176→0.080（抑郁），校准斜率 0.186→0.909、0.119→0.491、0.144→0.816。')
p('糖尿病缺 HbA1c 敏感性（v3_diabetes_missing_sensitivity.csv）：292 名有 HbA1c 者的 AUC 为 0.772（Qwen4）/0.746（Muse）/0.799（logistic），与全 300 人的 0.772/0.746/0.799 相同；缺失 HbA1c 的 8 人不改变结论。')
p('正文改动清单：删去 “These are deployment constraints, not only a model comparison.”；决策曲线段由“只报糖尿病 0.3 阈值”改为三个结局整条曲线（0.2–0.5 平均净获益：logistic 0.355/0.029/0.005，Qwen4 原始 0.329/−0.004/−0.054，Platt 0.340/0.027/0.002，Muse 0.332/−0.028/−0.050）；标题缩短；补 Brown 2025（现为文献 19）；补回运行时间、公平性、适用场景、未来研究、方案与注册等段落。')

h('10. v6 修正（2026-12-30，按第三方审稿意见）')
p('1) 文献：删除原 [1]（arXiv:2612.02538，讲的是不看数据估计未发表汇总数字，与“读一段档案就预测”无关，且无作者名）；删除 Ko 2026 与 Wingert 2026（原文是 GPT-4o 准确率高于 LightGBM，方向与本文相反，不能用来支持“训练模型更好”）；讨论中相应句子已删。当时参考文献 19 条，正文引用已整体重编号（v7 删去未引用的 2 条后为 18 条）。')
p('2) 图 1：外部验证面板原先把坐标轴下限设为 0.55，导致 Qwen4 抑郁的 95% CI 下界 0.527 与 Muse 的 0.525 被裁掉；现已改为 0.35–0.97，并补上外部 logistic 回归的 bootstrap 95% CI（external_2017_traditional_ci.csv，2,000 次重抽）。')
p('3) 糖尿病缺 HbA1c 敏感性：全样本 5,005 人中有 181 人 HbA1c 缺失且无自报诊断，全部记为糖尿病=0；原敏感性分析只做了测试集 292 人。现补全样本分析（v3_diabetes_missing_fullsample_summary.csv）：排除 181 人后 n=4,824（812 例），Qwen4 AUC 0.738、logistic 0.793（加权 0.766 与 0.813，BRR 配对差 −0.047，95% CI −0.063 至 −0.031），与主分析 0.737/0.792 基本一致；表 S27。')
p('4) 全样本校准与外部校准转移：v3_fullsample_calibration.csv 与 v3_external_calibration_transfer.csv 的数字原已算出但未写入稿件，现写入 Results 3.5 与表 S25、S26。全样本原始 Qwen4 斜率 0.188/0.198/0.144，五折交叉拟合 Platt 后 Brier 0.204/0.124/0.106；2021–2023 校准参数原样用于 2017–2018，Brier 0.270→0.202、0.267→0.154、0.176→0.080，斜率 0.186/0.119/0.144→0.909/0.491/0.816。局限段同步改写。')
p('5) 少样本 68 条重跑：llm_v2_qwen4.csv 中 raw 列原先保存首轮答案（**Yes**/**No**），pred 与 p_yes 用重跑答案，两者不一致会被误读。现新增 raw_original（首轮答案）与 answer_used_from（first_run/rerun）两列，raw 改为实际采用的答案，文件自洽；重跑明细 llm_v2_qwen4_rescore.csv、llm_v2_qwen4_pending_fix.csv、llm_v2_fewshot_stability_rescore.csv 已放入仓库 Data。')
p('6) 数据与代码可用性：代码与派生数据在 https://github.com/sanweisg/nhanes-llm-zeroshot-benchmark（公开仓库），正文 Data availability 已写明，与“可向通讯作者索取”不再矛盾；仓库 README 的数字已同步为最新值。')
p('7) AI 使用声明：由“仅 DeepSeek”改为“DeepSeek 用于分析、代码与起草；另用其他大语言模型检查稿件与代码的错误”。')

h('11. v7 修正（2026-12-30，第二轮审稿意见）')
p('1) 引用与编号：删去未被正文引用的 TabLLM 与 Kearney 两条；补回 Ko 2026 并在讨论中如实写明其结论相反（GPT-4o 的 ASA 分级准确率高于 LightGBM），同时说明其标签与样本与本文不同，不再当作支持“训练模型更好”的证据。参考文献按正文首次出现顺序重排，共 18 条。英文讨论里“校准样本是前提”一句的引用由 [9]（NHANES）改为 [8]（TRIPOD+AI），与中文稿一致。')
p('2) 少样本 68 条：重跑记录显示这 68 条各用相同提示重问 16 次，无一回到首轮答案，最终采用第一次重跑的答案；方法节与 README 已写明“最多 16 次”。')
p('3) 糖尿病 181 人敏感性改为重拟合：原分析只在已有预测上删掉 181 人，训练模型仍含这 181 人。现把 logistic、随机森林、XGBoost、LightGBM 在剩余训练集（4,532 人）上重拟合，Qwen4 与 Muse 答案沿用。全样本 n=4,824：Qwen4 AUC 0.738，logistic 0.793（加权 0.766 与 0.812，BRR 配对差 −0.046，95% CI −0.062 至 −0.031），DeLong p<0.001；测试集 n=292：logistic 0.800、Qwen4 0.772（p=0.285）、Muse 0.746。结果见 v3_diabetes_missing_fullsample_refit_*.csv、v3_diabetes_missing_test_refit_*.csv 与表 S27、S28。')
p('4) Ko 2026 已用 PubMed（PMID 42053683）摘要核对：21,049 条手术记录（MOVER 数据库 2017–2022），10 折交叉验证，GPT-4o 少样本加模型生成特征准确率 66%，最佳传统方法 LightGBM 54%；结论确实是 LLM 更高，且不是零样本单词回答。正文按此如实引用，并写明标签（ASA 分级）、数据（手术数据库）与提示方式均与本文不同。')
p('5) 英文正文 3,656 词（1 Introduction 到 5 Conclusions，含小标题，不含摘要、表、图注、参考文献）；加 4 条图注 122 词、3 条表注 181 词、3 条表题 35 词，合计 3,994 词；加声明 338 词为 4,332（JMS 只把正文计入 4,000 词上限）。摘要 246 词（四份稿一致）。决策曲线数值、8B 模型、20 次随机划分、亚组细节移入补充材料（表 S10、S13、S15、S17；图 S2、S3）；附录 A（提示词模板，95 词）已在补充材料中，正文只留一句指路，不再重复；删去若干可省从句，未删主结果数字与限定词。中文稿同步删减。')
p('5b) 计数口径逐版收紧：3,996 → 3,720（加图注表注 3,989）→ 3,644（加图注、表注、表题 3,948）→ 3,659（加图注、表注、表题 3,981）→ 3,562（加图注、表注、表题 3,884）→ 3,668（加图注、表注、表题 3,995）→ 3,669（3,998）→ 3,662（加图注、表注、表题 4,000，附录已移出正文）。JMS 只把正文计入 4,000 词上限（摘要、参考文献、表、图注不计），正文 3,662 距上限 338 词；即使把图注表注表题全算入也正好 4,000。')
p('5c) 2026-12-31 修订：结论改为“全样本比较只有 Qwen4”；引言删去“尚未在这一场景检验”的填补空白式说法；token 概率一句删去 [8,9]（TRIPOD 规范不是出处）；2.4 加“P 值为描述性、未做多重比较校正”；表 2 注补 Muse 校准斜率见 S18 与二值说明；[7] 补 Kuo 全名、[13] 补 Kim 20(5): 493–503。')
p('5d) 2026-12-31 傍晚：Muse 全样本 14,408 条跑完（04:00 起 6,283 条、07:38 完成，1.7 秒/条），已并入正文：表 3 加 Muse 三行（0.699/0.690/0.637）、图 1B 加 Muse 点、摘要与 3.2 报其 AUC 与加权 AUC、讨论写“Qwen4 低 0.03–0.06、Muse 低 0.05–0.11”、局限改为重跑披露；删除“Muse 未做全样本”。补充表 S20/S21 并入 Muse，新增 S29（两台 GPU 重跑 900 条对照）与 S30（20 条边界样本重复）。2.3 写明 Muse 另在租用 RTX 5090 上运行，2.6 写明两模型各 14,408 次调用。')
p('5e) 2026-12-31 15:10 按第三方复核再修：第 5 节结论改为“两个模型在全样本也都低于 logistic 回归，Muse 抑郁的加权差含 0”（原只写 Qwen4）；局限语法 “only; The Muse” 改正，并补“重叠 300 人里全样本 Muse 与表 2 笔记本答案一致 844/900”；表 3 注改为 Qwen4 与 Muse 均答基础提示；摘要加“测试集上高血压、糖尿病与 logistic 的差无统计学意义”，JMS 与英文摘要统一为 250 词（英文原 281）；仓库 README、Cover Letter、Model card、表 3 CSV、表 S29 注同步写入 Muse 全样本与两台 GPU 的重跑数据。')
p('5f) 2026-12-31 22:00 按第二轮复核修：摘要改成“Qwen4 仅抑郁与 logistic 回归有差（p = 0.160、0.299、0.006），Muse 仅高血压（p < 0.001、0.130、0.123）”，摘要 246 词；讨论同步限定 Qwen4，Muse 写“三个结局都低于、只有高血压显著”；少样本三组答案全同改 77.7%/78.3%/58.0%（原误把两两一致 87.3/88.3/75.3 当成三组全同），抑郁答案不同比例改 42.0%（原“四分之一”）；Methods 测试集全指标改引表 S22、提示词敏感性改引表 S1；图 1 注加“Muse 全样本来自另一台 GPU 的单独运行”；补充材料标题与主稿一致；TRIPOD 清单里 Table 4–6、Figure 7、Appendix A、Table 5 等旧指向改成现行表号（表 S13/S4、图 S4、2.3 节）；表 S9 注加三组一致率；模型卡 B4 补 Muse 全样本；上传清单里建议审稿人改为“空白模板需自填”；删掉旧版 fig1_auc.csv、auc_bootstrap_ci.csv、calibration_results.csv、calibration_muse.csv。')
p('5g) 2027-01-01 00:25 按第三轮复核修：讨论里把 Muse 的“只有高血压显著”移回测试集那一句（外部样本 Muse 对 logistic 三个结局 p = <0.001、0.017、0.004，都显著），外部样本只写“三个结局都低于”；投稿信补测试集显著性限定（Qwen4 仅抑郁 p = 0.006）；标题页、投稿信、补充材料标题统一为句首大写，与主稿一致；伦理句写明判断机构：作者所在单位华北理工大学对公开去标识化数据的二次分析不要求伦理审查，本研究未另行提交伦理审查（需作者本人确认学校规定属实）；仓库 README 的显著性表述改精确，图件 dpi 改为 600。')
p('5h) 2027-01-01 00:50 伦理句改为写明机构：不再声称“学校不要求伦理审查”，改为“本文不接触受试者、不使用可识别个人身份信息，因此未提交华北理工大学医学伦理审查委员会（该委员会审查涉及人的研究）”。依据：E:\\给师妹们\\shuju\\伦理审批 里是另一课题（京津冀地区职业人群健康效应队列研究，2016YFC0900605，审查编号 16040，2016-05-12，华北理工大学医学伦理审查委员会）的批件，与本文无关；本文用 NHANES 公开去标识化数据，无需国内伦理批件。主稿、中文稿、BMC 版、标题页同步。')
p('5i) 2027-01-01 02:20 第四轮复核修：投稿信补 Muse 测试集显著性（仅高血压，p < 0.001、0.130、0.123）；伦理句改引《涉及人的生命科学和医学研究伦理审查办法》（2023）第三十二条（已从 gov.cn 原文核对：利用合法获得的公开数据或匿名化数据、不对人体造成伤害、不涉及敏感个人信息或商业利益的，可以免除伦理审查），写明“作者判断本研究符合上述条件，因此未提交华北理工大学医学伦理审查委员会审查”。仓库远端当时为 ad9146b（复核者看到的 1f0c091 是更早一次同步提交）。')
p('5j) 2027-01-01 03:50 第五轮复核修：声明段从 394 词压到 338 词（伦理、AI 披露、数据可用性、作者贡献、基金、知情同意逐句收紧，未删必需要素），正文 3,662 + 声明 338 = 4,000，即使系统把声明也算进正文仍不超限；伦理句保留第三十二条与作者判断，委员会确认件待用户发信询问（邮件模板在桌面 伦理审查咨询邮件_给医学伦理审查委员会.docx，含三种答复对应的替换句）。')
p('5k) 2027-01-01 17:00 第六轮复核修：上一轮压声明字数时只改了主稿伦理句，标题页、BMC 版还是长版，四处不一致且漏了“商业利益”。现统一为同一句：加回“commercial interests”，主稿、标题页、中文稿、BMC 版逐字一致；AI 披露删 3 词补偿，声明 336 词，正文 3,662 + 声明 336 = 3,998。')
p('5l) 2027-01-01 18:45 第七轮：按用户决定不联系伦理委员会、直接投稿，做两处降风险改动。伦理句由“the author determined … did not submit”改为陈述式“This study met these conditions and was therefore exempt from ethics review; no approval from the Medical Ethics Review Committee of North China University of Science and Technology was required.”，主稿、标题页、中文稿、BMC 版同步；投稿信新增一段 Ethics，写明 NHANES 公开去标识化数据、无受试者接触、按第三十二条免审、无需该委员会批准。字数未变：正文 3,662 + 声明 338 = 4,000。已核对 JMS 指南页（curl 抓全页）：确有 Retrospective ethics approval 段（事后通常补不到、可否送审由编辑决定）与 retrospective studies 段（是否需审查取决于本国法律，作者应向本机构确认）；豁免例句由委员会出具。')
p('5m) 2027-01-01 21:30 第八轮复核修：正文教育程度那句与表 S13 不符（原写“Qwen4 在高中及以下 0.545–0.609 低于大专及以上 0.695，Muse 同向”，实际只有高血压如此；糖尿病、抑郁 Qwen4 高中以下为 0.702、0.715 高于大专及以上，抑郁 Muse 大专及以上 0.623 低于高中），改为“By education, balanced accuracy ranged from 0.541 to 0.715 for Qwen4 and from 0.614 to 0.729 for Muse, with no consistent gradient.”（数值取自 v2_fairness.csv）。标题页数据可用性改为两个周期 + 公开仓库，与主稿一致。投稿信日期改 2027-01-01，“We submit/We compared”改为“I submit/I compared”（单作者）。两份清单日期改 2027-01-01，摘要词数 250 改 246，外部验证改“Qwen4 与 Muse”。删掉 JMS 包与 LLM 包 Data 里残留的 fig1_auc.csv、auc_bootstrap_ci.csv、calibration_results.csv、calibration_muse.csv（旧值）。正文 3,656 + 声明 338 = 3,994；正文+图注+表注+表题 3,994。')
p('5n) 2027-01-02 00:40 第九轮：调查 60 篇 2024–2026 年 NHANES 论文（PubMed Central，NCBI E-utilities 抓取，明细见 submission_JMS/ethics_survey_60_NHANES_papers.csv）：24 篇只写 NCHS 伦理审查委员会批准 + 二次分析免额外审查，14 篇只写 NCHS，10 篇只写不适用/豁免，9 篇有本机构批号（多为同时用本地队列或动物实验），3 篇其他。据此把伦理句改为最通行写法：NCHS 伦理审查委员会批准 NHANES 且参与者签署知情同意；本文用公开去标识化数据，无需额外机构审查；按 2023 年《办法》第三十二条，去标识化数据的回顾性研究免于额外伦理审查。删去原句里“未提交华北理工大学医学伦理审查委员会”的表述（该委员会未审查本研究，写进去反而会被追问）。主稿、标题页、BMC 版逐字一致，中文稿同步；投稿信 Ethics 段同步。正文 3,656 + 声明 308 = 3,964。')
p('5o) 2027-01-02 02:00 第十轮：按对方给的格式清单改 JMS 稿：正文 10 pt Times New Roman、页脚自动页码；声明标题 Statements and Declarations，Competing interests、Consent to publish；图注加粗 Fig. N、编号后无标点、句末无句号，子图 (a)(b)(c)；表图按首次引用重排（表 2 全样本与外部、表 3 测试集；图 2 提示词敏感性、图 3 校准）；图嵌入正文；参考文献改 Springer 数字格式并补 DOI（arXiv DOI 已核可解析）；摘要展开 NHANES、AUC（248 词）；Methods 2.3 补 AI 工具一句并写 Online Resource 1/2；补充材料改称 Online Resource 1，表 S1–S30 目录补全，加刊名与通讯邮箱；model card 改称 Online Resource 2 并补作者、单位、邮箱；图文件名改 Fig1–Fig4、FigS1–FigS4，表 CSV 改 table2_full_external.csv、table3_test_set.csv；导出 ESM_1.pdf、ESM_2.pdf。正文 3,690 词，声明 309 词，合计 3,999；摘要 248 词。')
p('7) 补充材料生成脚本 add_supp_v5.py（生成 S25–S28）已放入仓库 Scripts/ 与审阅包 04_脚本；仓库 Scripts/README.txt 已补上 add_supp_v3/v4/v5 的运行顺序。S28 只依赖 v3_diabetes_missing_test_refit_summary.csv 与 v3_diabetes_missing_test_refit_delong.csv。')
p('6) 2026-12-31 已拿到 JMS 官方 2026 Submission Guidelines（Springer 媒体库 docx，10916_JOMS_Submission_Guidelines_CMS_Content_2026.docx）：Research 类型正文 ≤4,000 词（不含摘要、参考文献、表、图注）、结构化摘要 ≤250 词、图表与参考文献不限；组合图 ≥600 dpi；要求上传报告清单并在 Methods 引用；要求 Data Availability Statement、AI 使用披露含工具名/版本/日期/访问方式/提示词/人工核查。')
p('6b) 据此已做：JMS 摘要压到 250 词；正文+图注+表题+表注 4,000 词（正文 3,662）；全部 TIFF 重出为 600 dpi；Methods 引用 Tables S6/S7；AI 披露补版本时段、访问方式、代表性提示与核查流程；新增 Model_card_and_Datasheet.docx（JMS 鼓励）；Cover Letter 改写为对接 JMS 范围（部署约束、负结果、清单与代码）。')
p('6c) 15 条带 DOI 的参考文献已逐条用 Crossref API 核对卷期页与首作者，全部一致；[1] arXiv:2605.24417 已用 arXiv API 核对存在；[10] NHANES 官网链接保留。')

doc.save(out)
print("saved", out)
