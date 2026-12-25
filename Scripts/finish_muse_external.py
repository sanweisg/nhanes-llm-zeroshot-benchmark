# -*- coding: utf-8 -*-
"""Runs after llm_external_2017_muse.csv reaches 900 rows.
Computes Muse external metrics, writes summaries, updates manuscripts,
rebuilds all deliverables, copies to packages, commits and pushes to GitHub."""
import os, subprocess, sys, time, shutil
import pandas as pd, numpy as np
from sklearn.metrics import roc_auc_score, balanced_accuracy_score, brier_score_loss
from scipy import stats
from docx import Document

BASE = r"C:\Users\Administrator\Documents\deepseek-harness\default-workspace\nhanes_fairness"
PKG = r"C:\Users\Administrator\Desktop\LLM_NHANES_投稿包"
JMS = r"C:\Users\Administrator\Desktop\JMS_投稿包"
REPO = r"C:\Users\Administrator\Documents\deepseek-harness\default-workspace\gh_repo_nhanes_llm"
os.chdir(BASE)


def compute_midrank(x):
    J = np.argsort(x); Z = x[J]; N = len(x); T = np.zeros(N, dtype=float); i = 0
    while i < N:
        j = i
        while j < N and Z[j] == Z[i]: j += 1
        T[i:j] = 0.5 * (i + j - 1) + 1
        i = j
    T2 = np.empty(N, dtype=float); T2[J] = T
    return T2


def fastDeLong(preds, y_true):
    preds = np.asarray(preds)
    if preds.ndim == 1: preds = preds[None, :]
    y_true = np.asarray(y_true); k, m = preds.shape
    n1 = int(y_true.sum()); n0 = m - n1
    aucs = np.zeros(k); s = np.zeros((k, k)); v01s = []; v10s = []
    for r in range(k):
        pos = preds[r, y_true == 1]; neg = preds[r, y_true == 0]
        tx = compute_midrank(pos); ty = compute_midrank(neg)
        tz = compute_midrank(np.concatenate([pos, neg]))
        aucs[r] = (tz[:n1].sum() - n1 * (n1 + 1) / 2) / (n1 * n0)
        v01s.append((tz[:n1] - tx) / n0); v10s.append(1 - (tz[n1:] - ty) / n1)
    for i in range(k):
        for j in range(k):
            s[i, j] = np.cov(v01s[i], v01s[j])[0, 1] / n1 + np.cov(v10s[i], v10s[j])[0, 1] / n0
    return aucs, s


def p_str(p):
    return "<0.001" if p < 0.001 else f"{p:.3f}"


muse = pd.read_csv("llm_external_2017_muse.csv")
assert len(muse) == 900, f"muse rows {len(muse)}"
assert (muse.finish_reason == "stop").all(), "non-stop rows present"

rng = np.random.default_rng(7)
rows = []; drows = []
tr = pd.read_csv("external_2017_traditional_pred.csv")
qwen = pd.read_csv("llm_external_2017_qwen4.csv")
for o in ["HTN", "DIAB", "DEPR"]:
    ext = pd.read_csv(f"test300_2017_{o}.csv"); y = ext[o].values.astype(int)
    ms = muse[muse.outcome == o].sort_values("idx").reset_index(drop=True)
    assert len(ms) == len(y) == 300
    p = ms.p_yes.values.astype(float); pred = ms.pred.values.astype(int)
    aucs = []
    for _ in range(2000):
        i = rng.integers(0, len(y), len(y))
        if len(set(y[i])) < 2: continue
        aucs.append(roc_auc_score(y[i], p[i]))
    rows.append(dict(outcome=o, model="Muse-30B", n=len(y), auc=roc_auc_score(y, p),
                     auc_lo=np.percentile(aucs, 2.5), auc_hi=np.percentile(aucs, 97.5),
                     bacc=balanced_accuracy_score(y, pred), brier=brier_score_loss(y, p),
                     yes_rate=pred.mean(), true_rate=y.mean()))
    pl = tr[(tr.outcome == o) & (tr.model == "Logistic")].set_index("SEQN").loc[ext.SEQN].p.values
    pq = qwen[qwen.outcome == o].sort_values("idx").p_yes.values
    a, cov = fastDeLong(np.vstack([pl, p]), y)
    l = np.array([[1, -1]]); z = (a[0] - a[1]) / np.sqrt((l @ cov @ l.T)[0, 0])
    drows.append(dict(outcome=o, comparison="Logistic vs Muse", auc1=a[0], auc2=a[1], z=z, p=2 * stats.norm.sf(abs(z))))
    a, cov = fastDeLong(np.vstack([pq, p]), y)
    z = (a[0] - a[1]) / np.sqrt((l @ cov @ l.T)[0, 0])
    drows.append(dict(outcome=o, comparison="Qwen4 vs Muse", auc1=a[0], auc2=a[1], z=z, p=2 * stats.norm.sf(abs(z))))

summ = pd.DataFrame(rows); summ.to_csv("external_2017_muse_summary.csv", index=False)
delong = pd.DataFrame(drows); delong.to_csv("external_2017_muse_delong.csv", index=False)
print(summ.round(3).to_string(index=False)); print(delong.round(4).to_string(index=False))

S = summ.set_index("outcome"); D = delong.set_index(["outcome", "comparison"])
o3 = ["HTN", "DIAB", "DEPR"]
m = [f"{S.loc[o,'auc']:.3f}" for o in o3]
mlo = [f"{S.loc[o,'auc_lo']:.3f}" for o in o3]; mhi = [f"{S.loc[o,'auc_hi']:.3f}" for o in o3]
yes = [f"{S.loc[o,'yes_rate']*100:.1f}" for o in o3]; bri = [f"{S.loc[o,'brier']:.3f}" for o in o3]
pl = [p_str(D.loc[(o, "Logistic vs Muse"), "p"]) for o in o3]
pq = [p_str(D.loc[(o, "Qwen4 vs Muse"), "p"]) for o in o3]

EN_SENT = (f" Muse-30B, answering the same external test sets with low reasoning effort, reached AUC {m[0]} (95% CI {mlo[0]}–{mhi[0]}), "
           f"{m[1]} ({mlo[1]}–{mhi[1]}) and {m[2]} ({mlo[2]}–{mhi[2]}); DeLong p against logistic regression was {pl[0]}, {pl[1]} and {pl[2]}, "
           f"and against Qwen4 {pq[0]}, {pq[1]} and {pq[2]}. It classified {yes[0]}%, {yes[1]}% and {yes[2]}% of respondents positive against observed 56.0%, 19.0% and 8.7%, "
           f"with Brier scores {bri[0]}, {bri[1]} and {bri[2]} (Table S16).")
if all(S.loc[o, "auc"] < pd.read_csv("external_2017_traditional.csv").query("outcome == @o and model == 'Logistic'").iloc[0].auc for o in o3):
    EN_SENT += " Muse was below logistic regression for all three outcomes."
ZH_SENT = (f"Muse-30B 以低推理强度回答同一批外部测试集，AUC 为 {m[0]}（95% CI {mlo[0]}–{mhi[0]}）、{m[1]}（{mlo[1]}–{mhi[1]}）、{m[2]}（{mlo[2]}–{mhi[2]}）；"
           f"与 logistic 回归的 DeLong 检验 p 值为 {pl[0]}、{pl[1]}、{pl[2]}，与 Qwen4 为 {pq[0]}、{pq[1]}、{pq[2]}。"
           f"其判阳率为 {yes[0]}%、{yes[1]}%、{yes[2]}%，实测为 56.0%、19.0%、8.7%，Brier 分数为 {bri[0]}、{bri[1]}、{bri[2]}（表 S16）。")
print(EN_SENT); print(ZH_SENT)


def append_to_para(path, anchor, sentence):
    doc = Document(path); hit = False
    for p in doc.paragraphs:
        if anchor in p.text and not hit:
            if p.runs:
                p.runs[-1].text = p.runs[-1].text + sentence
            else:
                p.add_run(sentence)
            hit = True
    doc.save(path)
    print('edit', os.path.basename(path), hit)
    return hit


def replace_text(path, old, new):
    doc = Document(path); hit = 0
    for p in doc.paragraphs:
        if old in p.text:
            # rebuild paragraph text across runs
            txt = p.text.replace(old, new)
            for r in p.runs[1:]:
                r.text = ''
            if p.runs:
                p.runs[0].text = txt
            hit += 1
    doc.save(path)
    print('replace', os.path.basename(path), old[:20], hit)
    return hit


def run(cmd):
    r = subprocess.run(cmd, cwd=BASE, capture_output=True, text=True, shell=True)
    print('RUN', cmd, r.returncode, (r.stdout or '')[-200:].replace('\n', ' | '))
    if r.returncode != 0:
        print(r.stderr[-500:])


run('python make_manuscript_v2.py')
append_to_para(os.path.join(PKG, "Manuscript_zero-shot_LLM_NHANES.docx"), "0.756 (95% CI", EN_SENT)
run('python make_manuscript_v2_zh.py')
append_to_para(os.path.join(PKG, "中文稿_LLM零样本预测NHANES.docx"), "0.756（95% CI", ZH_SENT)
run('python make_supp_v2.py')
append_to_para(os.path.join(PKG, "Cover_Letter.docx"), "0.756,", EN_SENT.replace(" (Table S16)", ""))
run('python make_manuscript_bmc.py')
run('python make_manuscript_jms.py')
run('python make_jms_package.py')
append_to_para(os.path.join(JMS, "Cover_Letter_JMS.docx"), "0.756,", EN_SENT.replace(" (Table S16)", ""))
run('python make_verification_v2.py')
append_to_para(os.path.join(PKG, "验证说明_论文来源_创新点_数据.docx"), "外部验证（NHANES 2017–2018", " " + ZH_SENT)
replace_text(os.path.join(PKG, "验证说明_论文来源_创新点_数据.docx"), "只做了 Qwen4，未在外部样本重新校准或重新训练", "做了 Qwen4 和 Muse，未在外部样本重新校准或重新训练")

# copy new files into packages
new_scripts = ["llm_external_muse.py", "finish_muse_external.py"]
new_data = ["llm_external_2017_muse.csv", "external_2017_muse_summary.csv", "external_2017_muse_delong.csv"]
for s in new_scripts:
    for d in [os.path.join(PKG, "Scripts"), os.path.join(JMS, "Scripts"), os.path.join(REPO, "Scripts")]:
        if os.path.isdir(d): shutil.copy2(os.path.join(BASE, s), d)
for f in new_data:
    for d in [os.path.join(PKG, "Data"), os.path.join(JMS, "Data"), os.path.join(REPO, "Data")]:
        if os.path.isdir(d): shutil.copy2(os.path.join(BASE, f), d)
print("copied")

# git commit + push with retry
def sh(cmd, cwd=REPO):
    r = subprocess.run(cmd, cwd=cwd, capture_output=True, text=True, shell=True)
    return r.returncode, (r.stdout or '') + (r.stderr or '')

rc, out = sh('git add -A')
rc, out = sh('git commit -m "Add Muse external validation (NHANES 2017-2018) and update manuscripts"')
print('commit', rc, out[-200:])
tok = subprocess.run('gh auth token', capture_output=True, text=True, shell=True).stdout.strip()
import base64
b64 = base64.b64encode(f"x-access-token:{tok}".encode()).decode()
pushed = False
for i in range(12):
    rc, out = sh(f'git -c http.extraHeader="Authorization: Basic {b64}" -c credential.helper= push origin main')
    if rc == 0:
        pushed = True; break
    time.sleep(20)
print('pushed', pushed)
open("MUSE_EXTERNAL_DONE.flag", "w").write("ok pushed=%s\n" % pushed)
