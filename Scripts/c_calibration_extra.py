import pandas as pd, numpy as np
from sklearn.linear_model import LogisticRegression
from scipy.optimize import minimize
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

def cal_stats(y, p):
    eps = 1e-6; p = np.clip(p, eps, 1 - eps)
    lp = np.log(p / (1 - p))
    lr = LogisticRegression(C=1e9, max_iter=5000).fit(lp.reshape(-1, 1), y)
    slope = lr.coef_[0][0]; intercept = lr.intercept_[0]
    def nll(a):
        z = a[0] + lp
        return np.sum(np.logaddexp(0, z) - y * z)
    citl = minimize(nll, [0.0]).x[0]
    return intercept, slope, citl

tp = pd.read_csv("traditional_v2_pred.csv")
q = pd.read_csv("llm_v2_qwen4.csv"); m = pd.read_csv("llm_v2_muse.csv")
q8 = pd.read_csv("llm_v2_qwen3_8b.csv"); l8 = pd.read_csv("llm_v2_llama31_8b.csv")
rows = []; drow = []
for o in ["HTN", "DIAB", "DEPR"]:
    test = pd.read_csv(f"test300_v2_{o}.csv"); y = test[o].values.astype(int)
    series = {
        "Qwen4 raw": q[(q.outcome == o) & (q.prompt == "basic")].sort_values("idx").p_yes.values,
        "Muse raw": m[m.outcome == o].sort_values("idx").p_yes.values,
        "Qwen3-8B raw": q8[q8.outcome == o].sort_values("idx").p_yes.values,
        "Llama-3.1-8B raw": l8[l8.outcome == o].sort_values("idx").p_yes.values,
        "Logistic": tp[(tp.outcome == o) & (tp.model == "Logistic")].set_index("SEQN").loc[test.SEQN].p.values,
    }
    for name, p in series.items():
        ic, sl, citl = cal_stats(y, p)
        rows.append(dict(outcome=o, model=name, cal_intercept=round(ic, 3), cal_slope=round(sl, 3), citl=round(citl, 3)))
    pl = series["Logistic"]
    for nm in ["Qwen3-8B raw", "Llama-3.1-8B raw"]:
        aucs, cov = fastDeLong(np.vstack([pl, series[nm]]), y)
        l = np.array([[1, -1]]); z = (aucs[0] - aucs[1]) / np.sqrt((l @ cov @ l.T)[0, 0])
        drow.append(dict(outcome=o, comparison=f"Logistic vs {nm.replace(' raw','')}", auc1=aucs[0], auc2=aucs[1], z=z, p=2 * stats.norm.sf(abs(z))))
pd.DataFrame(rows).to_csv("v2_calibration_slope_extra.csv", index=False)
pd.DataFrame(drow).to_csv("v2_delong_8b.csv", index=False)
print(pd.DataFrame(rows).round(3).to_string(index=False))
print(pd.DataFrame(drow).round(4).to_string(index=False))
