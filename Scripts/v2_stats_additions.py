import pandas as pd, numpy as np
from scipy import stats
from sklearn.metrics import roc_auc_score, balanced_accuracy_score, brier_score_loss
from sklearn.linear_model import LogisticRegression

q = pd.read_csv("llm_v2_qwen4.csv"); m = pd.read_csv("llm_v2_muse.csv")
tp = pd.read_csv("traditional_v2_pred.csv"); cal = pd.read_csv("llm_v2_qwen_cal.csv")
rng = np.random.default_rng(7)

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
    y_true = np.asarray(y_true)
    k, m = preds.shape
    n1 = int(y_true.sum()); n0 = m - n1
    aucs = np.zeros(k); s = np.zeros((k, k))
    v01s = []; v10s = []
    for r in range(k):
        pos = preds[r, y_true == 1]; neg = preds[r, y_true == 0]
        tx = compute_midrank(pos); ty = compute_midrank(neg)
        tz = compute_midrank(np.concatenate([pos, neg]))
        aucs[r] = (tz[:n1].sum() - n1 * (n1 + 1) / 2) / (n1 * n0)
        v01s.append((tz[:n1] - tx) / n0)
        v10s.append(1 - (tz[n1:] - ty) / n1)
    for i in range(k):
        for j in range(k):
            s[i, j] = np.cov(v01s[i], v01s[j])[0, 1] / n1 + np.cov(v10s[i], v10s[j])[0, 1] / n0
    return aucs, s

def delong_test(y, p1, p2):
    aucs, s = fastDeLong(np.vstack([p1, p2]), y)
    l = np.array([[1, -1]])
    z = (aucs[0] - aucs[1]) / np.sqrt((l @ s @ l.T)[0, 0])
    p = 2 * stats.norm.sf(abs(z))
    return aucs[0], aucs[1], z, p
def delong_test(y, p1, p2):
    aucs, s = fastDeLong(np.vstack([p1, p2]), y)
    l = np.array([[1, -1]])
    z = (aucs[0] - aucs[1]) / np.sqrt((l @ s @ l.T)[0, 0])
    p = 2 * stats.norm.sf(abs(z))
    return aucs[0], aucs[1], z, p

rows = []
for o in ["HTN", "DIAB", "DEPR"]:
    test = pd.read_csv(f"test300_v2_{o}.csv"); y = test[o].values.astype(int)
    pq = q[(q.outcome == o) & (q.prompt == "basic")].sort_values("idx").p_yes.values
    pm = m[m.outcome == o].sort_values("idx").p_yes.values
    pl = tp[(tp.outcome == o) & (tp.model == "Logistic")].set_index("SEQN").loc[test.SEQN].p.values
    for name, a, b in [("Logistic vs Qwen4", pl, pq), ("Logistic vs Muse", pl, pm), ("Qwen4 vs Muse", pq, pm)]:
        a1, a2, z, p = delong_test(y, a, b)
        rows.append(dict(outcome=o, comparison=name, auc1=round(a1, 3), auc2=round(a2, 3), z=round(z, 3), p=round(p, 4)))
pd.DataFrame(rows).to_csv("v2_delong.csv", index=False)
print(pd.DataFrame(rows).to_string(index=False))

# calibration intercept and slope (Qwen raw and Platt; logistic)
def cal_stats(y, p):
    eps = 1e-6; lp = np.log(np.clip(p, eps, 1-eps) / (1 - np.clip(p, eps, 1-eps)))
    # slope: logistic regression y ~ lp, intercept free
    lr = LogisticRegression(C=1e9, max_iter=5000).fit(lp.reshape(-1, 1), y)
    slope = lr.coef_[0][0]; intercept = lr.intercept_[0]
    # calibration-in-the-large: offset model with slope fixed 1
    from scipy.optimize import minimize
    def nll(a):
        z = a[0] + lp
        return np.sum(np.logaddexp(0, z) - y * z)
    citl = minimize(nll, [0.0]).x[0]
    return intercept, slope, citl

rows = []
for o in ["HTN", "DIAB", "DEPR"]:
    test = pd.read_csv(f"test300_v2_{o}.csv"); y = test[o].values.astype(int)
    s = q[(q.outcome == o) & (q.prompt == "basic")].sort_values("idx")
    p = s.p_yes.values; c = cal[cal.outcome == o]
    lr = LogisticRegression().fit(c.p_yes.values.reshape(-1, 1), c["true"].values)
    pc = lr.predict_proba(p.reshape(-1, 1))[:, 1]
    pl = tp[(tp.outcome == o) & (tp.model == "Logistic")].set_index("SEQN").loc[test.SEQN].p.values
    for name, pp in [("Qwen4 raw", p), ("Qwen4 Platt", pc), ("Logistic", pl)]:
        ic, sl, citl = cal_stats(y, pp)
        rows.append(dict(outcome=o, model=name, cal_intercept=round(ic, 3), cal_slope=round(sl, 3), citl=round(citl, 3)))
pd.DataFrame(rows).to_csv("v2_calibration_slope.csv", index=False)
print("\n", pd.DataFrame(rows).to_string(index=False))

# bootstrap CI for balanced accuracy and Brier
rows = []
for o in ["HTN", "DIAB", "DEPR"]:
    test = pd.read_csv(f"test300_v2_{o}.csv"); y = test[o].values.astype(int)
    s = q[(q.outcome == o) & (q.prompt == "basic")].sort_values("idx")
    pm = m[m.outcome == o].sort_values("idx")
    pl = tp[(tp.outcome == o) & (tp.model == "Logistic")].set_index("SEQN").loc[test.SEQN]
    for name, pred, prob in [("Logistic", (pl.p.values >= 0.5).astype(int), pl.p.values),
                             ("Qwen4 basic", s.pred.values, s.p_yes.values), ("Muse", pm.pred.values, pm.p_yes.values)]:
        bs = []
        for _ in range(2000):
            i = rng.integers(0, 300, 300)
            if len(set(y[i])) < 2: continue
            bs.append([balanced_accuracy_score(y[i], pred[i]), brier_score_loss(y[i], prob[i])])
        bs = np.array(bs)
        rows.append(dict(outcome=o, model=name, bacc=round(balanced_accuracy_score(y, pred), 3),
                         bacc_lo=round(np.percentile(bs[:, 0], 2.5), 3), bacc_hi=round(np.percentile(bs[:, 0], 97.5), 3),
                         brier=round(brier_score_loss(y, prob), 3),
                         brier_lo=round(np.percentile(bs[:, 1], 2.5), 3), brier_hi=round(np.percentile(bs[:, 1], 97.5), 3)))
pd.DataFrame(rows).to_csv("v2_bacc_brier_ci.csv", index=False)
print("\n", pd.DataFrame(rows).to_string(index=False))


