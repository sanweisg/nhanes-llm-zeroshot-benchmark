# -*- coding: utf-8 -*-
"""Diabetes sensitivity excluding respondents with missing HbA1c and no self-reported diagnosis:
trained models are REFIT without those respondents (test set n=292; full sample n=4,824 with 5-fold OOF)."""
import pandas as pd, numpy as np
from sklearn.model_selection import StratifiedKFold
from sklearn.metrics import roc_auc_score, balanced_accuracy_score, brier_score_loss
from sklearn.linear_model import LogisticRegression
from sklearn.ensemble import RandomForestClassifier
from sklearn.preprocessing import OneHotEncoder, StandardScaler
from sklearn.compose import ColumnTransformer
from sklearn.pipeline import Pipeline
import xgboost as xgb, lightgbm as lgb
from scipy import stats

num = ["RIDAGEYR", "SEX", "INDFMPIR", "BMXBMI", "BMXWAIST", "SMOKE_CUR"]
cat = ["RIDRETH1", "EDU"]
feats = num + cat
o = "DIAB"

df = pd.read_csv("rep2021/nhanes_analytic_2021_v2.csv")
d = df.dropna(subset=feats + [o, "WTMEC2YR"]).reset_index(drop=True)
excl = (d.LBXGH.isna()) & (d.DIQ010 != 1)
print("n", len(d), "excluded", int(excl.sum()))
d = d[~excl].reset_index(drop=True)   # 4,824
print("after", len(d), "events", int(d[o].sum()))

test_all = pd.read_csv("test300_v2_DIAB.csv")
keep = ~((test_all.LBXGH.isna()) & (test_all.DIQ010 != 1))
pos = np.where(keep.values)[0]
test = test_all[keep].reset_index(drop=True)
print("test after exclusion", len(test), "events", int(test[o].sum()))


def make_models():
    pre = ColumnTransformer([("num", StandardScaler(), num), ("cat", OneHotEncoder(handle_unknown="ignore"), cat)])
    return {
        "Logistic": Pipeline([("pre", pre), ("clf", LogisticRegression(max_iter=5000))]),
        "Random forest": Pipeline([("pre", pre), ("clf", RandomForestClassifier(n_estimators=300, max_depth=8, min_samples_leaf=20, random_state=42, n_jobs=-1))]),
        "XGBoost": Pipeline([("pre", pre), ("clf", xgb.XGBClassifier(n_estimators=300, max_depth=4, learning_rate=0.05, subsample=0.8, colsample_bytree=0.8, eval_metric="logloss", random_state=42, n_jobs=4))]),
        "LightGBM": Pipeline([("pre", pre), ("clf", lgb.LGBMClassifier(n_estimators=300, max_depth=4, learning_rate=0.05, subsample=0.8, colsample_bytree=0.8, random_state=42, verbose=-1))]),
    }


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
    return est, est - 1.96 * se, est + 1.96 * se


# ---------- A. test set (n = 292), models refit on training without the 181 ----------
tr_idx = d.index[~d.SEQN.isin(test.SEQN)]
Xtr = d.loc[tr_idx, feats]; ytr = d.loc[tr_idx, o].astype(int).values
d_by = d.set_index("SEQN")
Xte = d_by.loc[test.SEQN, feats]; yte = d_by.loc[test.SEQN, o].astype(int).values
wte = d_by.loc[test.SEQN, "WTMEC2YR"].values
print("train", len(tr_idx), "test", len(test))
assert len(test) == len(test)

q = pd.read_csv("llm_v2_qwen4.csv")
qb = q[(q.outcome == o) & (q.prompt == "basic")].sort_values("idx").iloc[pos]
mu = pd.read_csv("llm_v2_muse.csv"); mu = mu[mu.outcome == o].sort_values("idx").iloc[pos]

rows = []
rng = np.random.default_rng(7)
series = {"Qwen4-35B": qb.p_yes.values, "Muse-30B": mu.p_yes.values}
fitted = {}
for name, m in make_models().items():
    m.fit(Xtr, ytr); p = m.predict_proba(Xte)[:, 1]; fitted[name] = p; series[name] = p
for name, p in series.items():
    pred = (p >= 0.5).astype(int)
    aucs = []
    for _ in range(2000):
        i = rng.integers(0, len(yte), len(yte))
        if len(set(yte[i])) < 2: continue
        aucs.append(roc_auc_score(yte[i], p[i]))
    rows.append(dict(outcome=o, model=name, n=len(yte), auc=roc_auc_score(yte, p), auc_lo=np.percentile(aucs, 2.5), auc_hi=np.percentile(aucs, 97.5),
                     bacc=balanced_accuracy_score(yte, pred), brier=brier_score_loss(yte, p), yes_rate=pred.mean()))
A = pd.DataFrame(rows)
pl = series["Logistic"]
dl = []
for name in ["Random forest", "XGBoost", "LightGBM", "Qwen4-35B", "Muse-30B"]:
    aucs, cov = fastDeLong(np.vstack([pl, series[name]]), yte)
    l = np.array([[1, -1]]); z = (aucs[0] - aucs[1]) / np.sqrt((l @ cov @ l.T)[0, 0])
    dl.append(dict(outcome=o, comparison=f"Logistic vs {name}", auc1=aucs[0], auc2=aucs[1], z=z, p=2 * stats.norm.sf(abs(z))))
A.to_csv("v3_diabetes_missing_test_refit_summary.csv", index=False)
pd.DataFrame(dl).to_csv("v3_diabetes_missing_test_refit_delong.csv", index=False)
print(A.round(3).to_string(index=False)); print(pd.DataFrame(dl).round(4).to_string(index=False))

# ---------- B. full sample (n = 4,824), 5-fold OOF, models refit ----------
y = d[o].astype(int).values
skf = StratifiedKFold(n_splits=5, shuffle=True, random_state=42)
preds = {k: np.zeros(len(d)) for k in ["Logistic", "Random forest", "XGBoost", "LightGBM"]}
for fold, (tri, tei) in enumerate(skf.split(d, y)):
    for name, m in make_models().items():
        m.fit(d.loc[tri, feats], y[tri])
        preds[name][tei] = m.predict_proba(d.loc[tei, feats])[:, 1]
    print("fold", fold, "done", flush=True)

qfull = pd.read_csv("llm_fullsample_qwen4.csv")
qfull = qfull[qfull.outcome == o].set_index("SEQN").loc[d.SEQN]
series_f = {"Qwen4-35B": qfull.p_yes.values, **preds}
rows = []
for name, p in series_f.items():
    w_est, w_lo, w_hi = brr_auc(y, p, d.WTMEC2YR.values, d.SDMVSTRA.values, d.SDMVPSU.values)
    rows.append(dict(outcome=o, model=name, n=len(y), auc=roc_auc_score(y, p), auc_w=w_est, auc_w_lo=w_lo, auc_w_hi=w_hi,
                     brier=brier_score_loss(y, p), bacc=balanced_accuracy_score(y, (p >= 0.5).astype(int)), yes_rate=(p >= 0.5).mean()))
B = pd.DataFrame(rows)
plf = preds["Logistic"]
dlf = []
for name in ["Random forest", "XGBoost", "LightGBM", "Qwen4-35B"]:
    aucs, cov = fastDeLong(np.vstack([plf, series_f[name]]), y)
    l = np.array([[1, -1]]); z = (aucs[0] - aucs[1]) / np.sqrt((l @ cov @ l.T)[0, 0])
    dlf.append(dict(outcome=o, comparison=f"Logistic vs {name}", auc1=aucs[0], auc2=aucs[1], z=z, p=2 * stats.norm.sf(abs(z))))
B.to_csv("v3_diabetes_missing_fullsample_refit_summary.csv", index=False)
pd.DataFrame(dlf).to_csv("v3_diabetes_missing_fullsample_refit_delong.csv", index=False)

# BRR paired weighted diff
w = d.WTMEC2YR.values; strata = d.SDMVSTRA.values; psu = d.SDMVPSU.values
rng2 = np.random.default_rng(7)
est = roc_auc_score(y, series_f["Qwen4-35B"], sample_weight=w) - roc_auc_score(y, plf, sample_weight=w)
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
    reps.append(roc_auc_score(y, series_f["Qwen4-35B"], sample_weight=w * mult) - roc_auc_score(y, plf, sample_weight=w * mult))
reps = np.array(reps)
se = np.sqrt(np.sum((reps - est) ** 2) / (64 * 0.25))
pd.DataFrame([dict(outcome=o, diff=est, lo=est - 1.96 * se, hi=est + 1.96 * se, se=se)]).to_csv("v3_diabetes_missing_fullsample_refit_brr.csv", index=False)
print(B.round(3).to_string(index=False)); print(pd.DataFrame(dlf).round(4).to_string(index=False))
print("BRR", round(est, 4), round(est - 1.96 * se, 4), round(est + 1.96 * se, 4))
