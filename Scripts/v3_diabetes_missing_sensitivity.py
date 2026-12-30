# -*- coding: utf-8 -*-
"""Sensitivity: exclude diabetes respondents whose HbA1c is missing and who did not report a diagnosis."""
import numpy as np, pandas as pd
from sklearn.metrics import roc_auc_score, brier_score_loss

d = pd.read_csv("rep2021/nhanes_analytic_2021_v2.csv")
feats = ["RIDAGEYR", "SEX", "RIDRETH1", "EDU", "INDFMPIR", "BMXBMI", "BMXWAIST", "SMOKE_CUR"]
a = d.dropna(subset=feats + ["DIAB", "WTMEC2YR"]).reset_index(drop=True)
sus = a[(a.LBXGH.isna()) & (a.DIQ010 != 1)]
print("diabetes analytic n", len(a), "suspected (LBXGH missing & DIQ010!=1)", len(sus))
test = pd.read_csv("test300_v2_DIAB.csv")
k = test.SEQN.isin(sus.SEQN).sum()
print("test rows affected", k)

keep = test[~test.SEQN.isin(sus.SEQN)].reset_index(drop=True)
y = keep.DIAB.astype(int).values
rows = []
q = pd.read_csv("llm_v2_qwen4.csv"); q = q[(q.outcome == "DIAB") & (q.prompt == "basic")].sort_values("idx")
p_q = q.p_yes.values[~test.SEQN.isin(sus.SEQN).values]
rows.append(dict(model="Qwen4-35B (basic)", auc=roc_auc_score(y, p_q), brier=brier_score_loss(y, p_q)))
m = pd.read_csv("llm_v2_muse.csv"); m = m[m.outcome == "DIAB"].sort_values("idx")
p_m = m.p_yes.values[~test.SEQN.isin(sus.SEQN).values]
rows.append(dict(model="Muse-30B", auc=roc_auc_score(y, p_m), brier=brier_score_loss(y, p_m)))
tr = pd.read_csv("traditional_v2_pred.csv")
for name in ["Logistic", "Random forest", "XGBoost", "LightGBM"]:
    t = tr[(tr.outcome == "DIAB") & (tr.model == name)].set_index("SEQN").loc[keep.SEQN]
    rows.append(dict(model=name, auc=roc_auc_score(y, t.p.values), brier=brier_score_loss(y, t.p.values)))
out = pd.DataFrame(rows)
out["n"] = len(keep); out["events"] = int(y.sum())
out.to_csv("v3_diabetes_missing_sensitivity.csv", index=False)
print(out.round(3).to_string(index=False))
