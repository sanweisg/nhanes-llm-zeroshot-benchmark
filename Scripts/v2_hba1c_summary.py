import pandas as pd, numpy as np
from sklearn.metrics import roc_auc_score, balanced_accuracy_score, brier_score_loss

test = pd.read_csv("test300_v2_DIAB.csv")
sub = test[test.LBXGH.notna()].reset_index(drop=True)
y = sub.DIAB.values.astype(int)
print("n", len(sub), "pos", int(y.sum()))

rows = []
q = pd.read_csv("llm_v2_qwen4.csv")
q0 = q[(q.outcome == "DIAB") & (q.prompt == "basic")].sort_values("idx").reset_index(drop=True)
q0 = q0[test.LBXGH.notna().values].reset_index(drop=True)
q1 = pd.read_csv("llm_v2_hba1c_qwen.csv").sort_values("idx").reset_index(drop=True)
assert len(q1) == len(sub)
for name, s in [("Qwen4 without HbA1c", q0), ("Qwen4 with HbA1c", q1)]:
    rows.append(dict(model=name, auc=roc_auc_score(y, s.p_yes.values), bacc=balanced_accuracy_score(y, s.pred.values),
                     brier=brier_score_loss(y, s.p_yes.values), yes_rate=s.pred.mean(), parse_ok=(s.finish_reason != "error").mean()))

tp = pd.read_csv("traditional_v2_pred.csv")
th = pd.read_csv("traditional_hba1c_pred.csv")
for name, df, col in [("Logistic without HbA1c", tp, "traditional"), ("Logistic with HbA1c", th, "hba1c")]:
    pass
# Muse on the same 292 respondents
m0 = pd.read_csv("llm_v2_muse.csv")
m0 = m0[m0.outcome == "DIAB"].sort_values("idx").reset_index(drop=True)
m0 = m0[test.LBXGH.notna().values].reset_index(drop=True)
m1 = pd.read_csv("llm_v2_hba1c_muse.csv").sort_values("idx").reset_index(drop=True)
assert len(m0) == len(sub) and len(m1) == len(sub)
for name, s in [("Muse without HbA1c", m0), ("Muse with HbA1c", m1)]:
    rows.append(dict(model=name, auc=roc_auc_score(y, s.p_yes.values), bacc=balanced_accuracy_score(y, s.pred.values),
                     brier=brier_score_loss(y, s.p_yes.values), yes_rate=s.pred.mean(), parse_ok=(s.finish_reason != "error").mean()))
# baseline traditional on the same 292 SEQNs
for m in ["Logistic", "Random forest", "XGBoost", "LightGBM"]:
    p0 = tp[(tp.outcome == "DIAB") & (tp.model == m)].set_index("SEQN").loc[sub.SEQN].p.values
    p1 = th[th.model == m].set_index("SEQN").loc[sub.SEQN].p.values
    for tag, p in [("without HbA1c", p0), ("with HbA1c", p1)]:
        rows.append(dict(model=f"{m} {tag}", auc=roc_auc_score(y, p), bacc=balanced_accuracy_score(y, (p >= 0.5).astype(int)),
                         brier=brier_score_loss(y, p), yes_rate=(p >= 0.5).mean(), parse_ok=1.0))
d = pd.DataFrame(rows); d.to_csv("v2_hba1c_sensitivity.csv", index=False)
print(d.round(3).to_string(index=False))
