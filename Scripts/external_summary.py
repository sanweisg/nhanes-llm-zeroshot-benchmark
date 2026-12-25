import pandas as pd, numpy as np
from sklearn.metrics import roc_auc_score, balanced_accuracy_score, brier_score_loss, accuracy_score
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
    y_true = np.asarray(y_true)
    k, m = preds.shape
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

rng = np.random.default_rng(7)
rows = []
for o in ["HTN", "DIAB", "DEPR"]:
    ext = pd.read_csv(f"test300_2017_{o}.csv"); y = ext[o].values.astype(int)
    q = pd.read_csv("llm_external_2017_qwen4.csv")
    s = q[q.outcome == o].sort_values("idx").reset_index(drop=True)
    assert len(s) == len(y)
    p = s.p_yes.values; pred = s.pred.values
    aucs = []
    for _ in range(2000):
        i = rng.integers(0, len(y), len(y))
        if len(set(y[i])) < 2: continue
        aucs.append(roc_auc_score(y[i], p[i]))
    rows.append(dict(outcome=o, model="Qwen4-35B", n=len(y), auc=roc_auc_score(y, p), auc_lo=np.percentile(aucs, 2.5), auc_hi=np.percentile(aucs, 97.5),
                     bacc=balanced_accuracy_score(y, pred), brier=brier_score_loss(y, p), yes_rate=pred.mean(), true_rate=y.mean()))
r = pd.DataFrame(rows)
r.to_csv("external_2017_qwen_summary.csv", index=False)
print(r.round(3).to_string(index=False))

# DeLong Qwen vs logistic (and vs best traditional) on the external sets
tr = pd.read_csv("external_2017_traditional_pred.csv")
drows = []
for o in ["HTN", "DIAB", "DEPR"]:
    ext = pd.read_csv(f"test300_2017_{o}.csv"); y = ext[o].values.astype(int)
    q = pd.read_csv("llm_external_2017_qwen4.csv"); s = q[q.outcome == o].sort_values("idx").reset_index(drop=True)
    for m in ["Logistic", "Random forest", "XGBoost", "LightGBM"]:
        pl = tr[(tr.outcome == o) & (tr.model == m)].set_index("SEQN").loc[ext.SEQN].p.values
        aucs, cov = fastDeLong(np.vstack([pl, s.p_yes.values]), y)
        l = np.array([[1, -1]]); z = (aucs[0] - aucs[1]) / np.sqrt((l @ cov @ l.T)[0, 0])
        drows.append(dict(outcome=o, comparison=f"{m} vs Qwen4", auc1=aucs[0], auc2=aucs[1], z=z, p=2 * stats.norm.sf(abs(z))))
d = pd.DataFrame(drows); d.to_csv("external_2017_delong.csv", index=False)
print(d.round(4).to_string(index=False))
