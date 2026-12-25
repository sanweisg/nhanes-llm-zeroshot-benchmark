import pandas as pd, numpy as np
from sklearn.linear_model import LogisticRegression

q = pd.read_csv("llm_v2_qwen4.csv"); cal = pd.read_csv("llm_v2_qwen_cal.csv")
tp = pd.read_csv("traditional_v2_pred.csv")
rows = []
for o in ["HTN", "DIAB", "DEPR"]:
    test = pd.read_csv(f"test300_v2_{o}.csv"); y = test[o].values.astype(int)
    s = q[(q.outcome == o) & (q.prompt == "basic")].sort_values("idx")
    p = s.p_yes.values; c = cal[cal.outcome == o]
    lr = LogisticRegression().fit(c.p_yes.values.reshape(-1, 1), c["true"].values)
    pc = lr.predict_proba(p.reshape(-1, 1))[:, 1]
    pl = tp[(tp.outcome == o) & (tp.model == "Logistic")].set_index("SEQN").loc[test.SEQN].p.values
    for name, prob in [("Qwen4 raw", p), ("Qwen4 Platt", pc), ("Logistic", pl)]:
        bins = pd.qcut(prob, 5, labels=False, duplicates="drop")
        for b in sorted(set(bins)):
            m = bins == b
            rows.append(dict(outcome=o, model=name, bin=int(b), n=int(m.sum()), mean_pred=float(prob[m].mean()), observed=float(y[m].mean())))
pd.DataFrame(rows).to_csv("fig5_calibration_v2.csv", index=False)
print(pd.DataFrame(rows).head(12).round(3).to_string(index=False))
