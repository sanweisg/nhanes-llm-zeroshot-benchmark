# -*- coding: utf-8 -*-
"""Recompute external-2017 DeLong tests involving Muse with the rescored Qwen4 outputs."""
import numpy as np, pandas as pd
from scipy import stats
from sklearn.metrics import roc_auc_score


def midrank(x):
    J = np.argsort(x); Z = x[J]; n = len(x); T = np.zeros(n); i = 0
    while i < n:
        j = i
        while j < n and Z[j] == Z[i]:
            j += 1
        T[i:j] = 0.5 * (i + j - 1) + 1; i = j
    T2 = np.empty(n); T2[J] = T
    return T2


def delong_p(y, p1, p2):
    n1 = int(y.sum()); n0 = len(y) - n1
    v01, v10, aucs = [], [], []
    for p in (p1, p2):
        pos, neg = p[y == 1], p[y == 0]
        tx, ty, tz = midrank(pos), midrank(neg), midrank(np.concatenate([pos, neg]))
        aucs.append((tz[:n1].sum() - n1 * (n1 + 1) / 2) / (n1 * n0))
        v01.append((tz[:n1] - tx) / n0); v10.append(1 - (tz[n1:] - ty) / n1)
    s00 = np.cov(v01[0], v01[0])[0, 1] / n1 + np.cov(v10[0], v10[0])[0, 1] / n0
    s11 = np.cov(v01[1], v01[1])[0, 1] / n1 + np.cov(v10[1], v10[1])[0, 1] / n0
    s01 = np.cov(v01[0], v01[1])[0, 1] / n1 + np.cov(v10[0], v10[1])[0, 1] / n0
    var = s00 + s11 - 2 * s01
    z = (aucs[0] - aucs[1]) / np.sqrt(var)
    return aucs[0], aucs[1], z, 2 * stats.norm.sf(abs(z))


rows = []
for o in ["HTN", "DIAB", "DEPR"]:
    t = pd.read_csv(f"test300_2017_{o}.csv")
    y = t[o].astype(int).values
    q = pd.read_csv("llm_external_2017_qwen4.csv"); q = q[q.outcome == o].sort_values("idx").p_yes.values
    m = pd.read_csv("llm_external_2017_muse.csv"); m = m[m.outcome == o].sort_values("idx").p_yes.values
    tr = pd.read_csv("external_2017_traditional_pred.csv")
    lg = tr[(tr.outcome == o) & (tr.model == "Logistic")].set_index("SEQN").loc[t.SEQN].p.values
    for name, p1 in [("Logistic", lg), ("Qwen4", q)]:
        a1, a2, z, p = delong_p(y, p1, m)
        rows.append(dict(outcome=o, comparison=f"{name} vs Muse", auc1=a1, auc2=a2, z=z, p=p))
out = pd.DataFrame(rows)
out.to_csv("external_2017_muse_delong.csv", index=False)
print(out.round(4).to_string(index=False))
