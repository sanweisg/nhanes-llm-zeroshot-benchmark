# -*- coding: utf-8 -*-
"""Full-sample diabetes sensitivity: exclude 181 respondents with missing HbA1c and no self-reported diagnosis."""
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


def brr_auc(y, p, w, strata, psu, R=64, r=0.5, seed=7):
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
    reps = np.array(reps)
    se = np.sqrt(np.sum((reps - est) ** 2) / (R * (1 - r) ** 2))
    return est, est - 1.96 * se, est + 1.96 * se, se


q = pd.read_csv("llm_fullsample_qwen4.csv")
oof = pd.read_csv("traditional_oof_fullsample.csv")
df = pd.read_csv("rep2021/nhanes_analytic_2021_v2.csv")
feats = ["RIDAGEYR", "SEX", "RIDRETH1", "EDU", "INDFMPIR", "BMXBMI", "BMXWAIST", "SMOKE_CUR"]

o = "DIAB"
d = df.dropna(subset=feats + [o, "WTMEC2YR"]).reset_index(drop=True)
n0 = len(d)
keep = ~((d.LBXGH.isna()) & (d.DIQ010 != 1))
d = d[keep].reset_index(drop=True)
y = d[o].astype(int).values
print("n before", n0, "after", len(d), "excluded", n0 - len(d), "events", int(y.sum()))

qs = q[q.outcome == o].set_index("SEQN").loc[d.SEQN]
series = {"Qwen4-35B": qs.p_yes.values}
for m in ["Logistic", "Random forest", "XGBoost", "LightGBM"]:
    series[m] = oof[(oof.outcome == o) & (oof.model == m)].set_index("SEQN").loc[d.SEQN].p.values

rng = np.random.default_rng(7)
rows = []
for name, p in series.items():
    pred = qs.pred.values.astype(int) if name == "Qwen4-35B" else (p >= 0.5).astype(int)
    aucs = []
    for _ in range(1000):
        i = rng.integers(0, len(y), len(y))
        if len(set(y[i])) < 2: continue
        aucs.append(roc_auc_score(y[i], p[i]))
    w_est, w_lo, w_hi, _ = brr_auc(y, p, d.WTMEC2YR.values, d.SDMVSTRA.values, d.SDMVPSU.values)
    rows.append(dict(outcome=o, model=name, n=len(y), auc=roc_auc_score(y, p), auc_lo=np.percentile(aucs, 2.5), auc_hi=np.percentile(aucs, 97.5),
                     bacc=balanced_accuracy_score(y, pred), brier=brier_score_loss(y, p), yes_rate=pred.mean(), true_rate=y.mean(),
                     auc_w=w_est, auc_w_lo=w_lo, auc_w_hi=w_hi))
r = pd.DataFrame(rows)

pl = series["Logistic"]
drows = []
for m in ["Random forest", "XGBoost", "LightGBM", "Qwen4-35B"]:
    aucs, cov = fastDeLong(np.vstack([pl, series[m]]), y)
    l = np.array([[1, -1]]); z = (aucs[0] - aucs[1]) / np.sqrt((l @ cov @ l.T)[0, 0])
    drows.append(dict(outcome=o, comparison=f"Logistic vs {m}", auc1=aucs[0], auc2=aucs[1], z=z, p=2 * stats.norm.sf(abs(z))))
dl = pd.DataFrame(drows)

# BRR paired weighted difference
w = d.WTMEC2YR.values; strata = d.SDMVSTRA.values; psu = d.SDMVPSU.values
rng2 = np.random.default_rng(7)
est = roc_auc_score(y, series["Qwen4-35B"], sample_weight=w) - roc_auc_score(y, pl, sample_weight=w)
reps = []
for _ in range(64):
    mult = np.ones(len(y))
    for h in np.unique(strata):
        idx = strata == h
        psus = np.unique(psu[idx])
        if len(psus) < 2: continue
        chosen = rng2.choice(psus, size=len(psus), replace=False)
        sign = np.where(psu[idx] == chosen[0], 1.0, -1.0)
        mult[idx] = 1 + 0.5 * sign
    reps.append(roc_auc_score(y, series["Qwen4-35B"], sample_weight=w * mult) - roc_auc_score(y, pl, sample_weight=w * mult))
reps = np.array(reps)
se = np.sqrt(np.sum((reps - est) ** 2) / (64 * 0.25))
brr = pd.DataFrame([dict(outcome=o, diff=est, lo=est - 1.96 * se, hi=est + 1.96 * se, se=se)])

r.to_csv("v3_diabetes_missing_fullsample_summary.csv", index=False)
dl.to_csv("v3_diabetes_missing_fullsample_delong.csv", index=False)
brr.to_csv("v3_diabetes_missing_fullsample_brr.csv", index=False)
print(r.round(3).to_string(index=False))
print(dl.round(4).to_string(index=False))
print(brr.round(4).to_string(index=False))
