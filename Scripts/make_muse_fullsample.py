# -*- coding: utf-8 -*-
import pandas as pd, numpy as np
from sklearn.metrics import roc_auc_score, balanced_accuracy_score, brier_score_loss
from scipy import stats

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

def brr_reps(y, p, w, strata, psu, R=64, r=0.5, seed=7):
    rng = np.random.default_rng(seed)
    est = roc_auc_score(y, p, sample_weight=w)
    reps = []
    strata = np.asarray(strata); psu = np.asarray(psu)
    for _ in range(R):
        mult = np.ones(len(y))
        for h in np.unique(strata):
            idx = strata == h
            psus = np.unique(psu[idx])
            if len(psus) < 2: continue
            chosen = rng.choice(psus, size=len(psus), replace=False)
            sign = np.where(psu[idx] == chosen[0], 1.0, -1.0)
            mult[idx] = 1 + r * sign
        reps.append(roc_auc_score(y, p, sample_weight=w * mult))
    return est, np.array(reps)

muse = pd.read_csv("llm_fullsample_muse.csv")
q = pd.read_csv("llm_fullsample_qwen4.csv")
oof = pd.read_csv("traditional_oof_fullsample.csv")
df = pd.read_csv("rep2021/nhanes_analytic_2021_v2.csv")
feats = ["RIDAGEYR","SEX","RIDRETH1","EDU","INDFMPIR","BMXBMI","BMXWAIST","SMOKE_CUR"]

rows, drows, brows = [], [], []
rng = np.random.default_rng(7)
for o in ["HTN", "DIAB", "DEPR"]:
    d = df.dropna(subset=feats + [o, "WTMEC2YR"]).reset_index(drop=True)
    y = d[o].astype(int).values
    ms = muse[muse.outcome == o].set_index("SEQN").loc[d.SEQN]
    ls = oof[(oof.outcome == o) & (oof.model == "Logistic")].set_index("SEQN").loc[d.SEQN]
    assert (ms["true"].values == y).all(), o
    pm = ms.p_yes.values; pl = ls.p.values
    pred = ms.pred.values.astype(int)
    aucs = []
    for _ in range(1000):
        i = rng.integers(0, len(y), len(y))
        if len(set(y[i])) < 2: continue
        aucs.append(roc_auc_score(y[i], pm[i]))
    w_est, w_lo, w_hi = np.percentile(aucs, 2.5), None, None
    est_m, reps_m = brr_reps(y, pm, d.WTMEC2YR.values, d.SDMVSTRA.values, d.SDMVPSU.values)
    se_m = np.sqrt(np.sum((reps_m - est_m) ** 2) / (64 * 0.25))
    rows.append(dict(outcome=o, model="Muse-30B", n=len(y), auc=roc_auc_score(y, pm),
                     auc_lo=np.percentile(aucs, 2.5), auc_hi=np.percentile(aucs, 97.5),
                     bacc=balanced_accuracy_score(y, pred), brier=brier_score_loss(y, pm),
                     yes_rate=pred.mean(), true_rate=y.mean(),
                     auc_w=est_m, auc_w_lo=est_m - 1.96 * se_m, auc_w_hi=est_m + 1.96 * se_m))
    a, cov = fastDeLong(np.vstack([pl, pm]), y)
    l = np.array([[1, -1]]); z = (a[0] - a[1]) / np.sqrt((l @ cov @ l.T)[0, 0])
    drows.append(dict(outcome=o, comparison="Logistic vs Muse-30B", auc1=a[0], auc2=a[1], z=z, p=2 * stats.norm.sf(abs(z))))
    est_l, reps_l = brr_reps(y, pl, d.WTMEC2YR.values, d.SDMVSTRA.values, d.SDMVPSU.values)
    diff_rep = reps_m - reps_l
    est_diff = est_m - est_l
    se_d = np.sqrt(np.sum((diff_rep - est_diff) ** 2) / (64 * 0.25))
    brows.append(dict(outcome=o, diff=est_diff, lo=est_diff - 1.96 * se_d, hi=est_diff + 1.96 * se_d, se=se_d))

r = pd.DataFrame(rows); r.to_csv("v3_fullsample_muse_summary.csv", index=False)
pd.DataFrame(drows).to_csv("v3_fullsample_muse_delong.csv", index=False)
pd.DataFrame(brows).to_csv("v3_fullsample_muse_brr_diff.csv", index=False)
print(r.to_string(index=False))
print()
print(pd.DataFrame(drows).to_string(index=False))
print()
print(pd.DataFrame(brows).to_string(index=False))
print()
print("Qwen4 reference rows:")
print(pd.read_csv("v2_fullsample_summary.csv").query("model=='Qwen4-35B'")[["outcome","auc","auc_w","brier","yes_rate"]].to_string(index=False))
