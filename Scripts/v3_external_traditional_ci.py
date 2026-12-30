# -*- coding: utf-8 -*-
"""Bootstrap 95% CIs for external 2017-2018 AUC of logistic regression and the other trained models."""
import pandas as pd, numpy as np
from sklearn.metrics import roc_auc_score

p = pd.read_csv("external_2017_traditional_pred.csv")
rng = np.random.default_rng(42)
rows = []
for (o, m), g in p.groupby(["outcome", "model"]):
    y = g.y.values; pr = g.p.values
    aucs = []
    for _ in range(2000):
        i = rng.integers(0, len(y), len(y))
        if len(set(y[i])) < 2: continue
        aucs.append(roc_auc_score(y[i], pr[i]))
    rows.append(dict(outcome=o, model=m, n=len(y), auc=roc_auc_score(y, pr),
                     auc_lo=np.percentile(aucs, 2.5), auc_hi=np.percentile(aucs, 97.5)))
r = pd.DataFrame(rows)
r.to_csv("external_2017_traditional_ci.csv", index=False)
print(r.round(3).to_string(index=False))
