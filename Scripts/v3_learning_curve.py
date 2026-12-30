# -*- coding: utf-8 -*-
"""Learning-curve comparison: logistic regression trained on n labelled respondents vs zero-shot LLM."""
import numpy as np, pandas as pd
from sklearn.compose import ColumnTransformer
from sklearn.preprocessing import StandardScaler, OneHotEncoder
from sklearn.pipeline import Pipeline
from sklearn.linear_model import LogisticRegression
from sklearn.metrics import roc_auc_score

df = pd.read_csv("rep2021/nhanes_analytic_2021_v2.csv")
feats = ["RIDAGEYR", "SEX", "RIDRETH1", "EDU", "INDFMPIR", "BMXBMI", "BMXWAIST", "SMOKE_CUR"]
num = ["RIDAGEYR", "SEX", "INDFMPIR", "BMXBMI", "BMXWAIST", "SMOKE_CUR"]
cat = ["RIDRETH1", "EDU"]
NS = [50, 100, 200, 300, 500, 1000, 2000]
rows = []
for o in ["HTN", "DIAB", "DEPR"]:
    test = pd.read_csv(f"test300_v2_{o}.csv")
    d = df.dropna(subset=feats + [o, "WTMEC2YR"]).reset_index(drop=True)
    tr = d[~d.SEQN.isin(test.SEQN)].reset_index(drop=True)
    te = d[d.SEQN.isin(test.SEQN)].reset_index(drop=True)
    yte = te[o].astype(int).values
    Xte = te[feats]
    pre = ColumnTransformer([("num", StandardScaler(), num), ("cat", OneHotEncoder(handle_unknown="ignore"), cat)])
    for n in NS + ["all"]:
        aucs = []
        for seed in range(20 if n != "all" else 1):
            if n == "all":
                sub = tr
            else:
                rng = np.random.default_rng(seed)
                pos = tr.index[tr[o] == 1].to_numpy(); neg = tr.index[tr[o] == 0].to_numpy()
                npos = int(round(n * len(pos) / len(tr)))
                sel = np.concatenate([rng.choice(pos, npos, replace=False), rng.choice(neg, n - npos, replace=False)])
                sub = tr.iloc[sel]
            m = Pipeline([("pre", pre), ("clf", LogisticRegression(max_iter=5000))])
            m.fit(sub[feats], sub[o].astype(int).values)
            aucs.append(roc_auc_score(yte, m.predict_proba(Xte)[:, 1]))
        rows.append(dict(outcome=o, n=(len(tr) if n == "all" else n), n_rep=(1 if n == "all" else 20),
                         auc_mean=np.mean(aucs), auc_sd=np.std(aucs, ddof=1) if len(aucs) > 1 else np.nan,
                         auc_min=np.min(aucs), auc_max=np.max(aucs)))
        print(o, n, round(np.mean(aucs), 3), flush=True)
pd.DataFrame(rows).to_csv("v3_learning_curve.csv", index=False)
print("saved v3_learning_curve.csv")
