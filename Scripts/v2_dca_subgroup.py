import pandas as pd, numpy as np
from sklearn.linear_model import LogisticRegression
from sklearn.metrics import balanced_accuracy_score

q = pd.read_csv("llm_v2_qwen4.csv"); m = pd.read_csv("llm_v2_muse.csv")
tp = pd.read_csv("traditional_v2_pred.csv"); cal = pd.read_csv("llm_v2_qwen_cal.csv")
rng = np.random.default_rng(7)
ths = np.round(np.arange(0.05, 0.61, 0.05), 2)

rows = []
for o in ["HTN", "DIAB", "DEPR"]:
    test = pd.read_csv(f"test300_v2_{o}.csv"); y = test[o].values.astype(int)
    s = q[(q.outcome == o) & (q.prompt == "basic")].sort_values("idx")
    p = s.p_yes.values; c = cal[cal.outcome == o]
    lr = LogisticRegression().fit(c.p_yes.values.reshape(-1, 1), c["true"].values)
    pc = lr.predict_proba(p.reshape(-1, 1))[:, 1]
    pl = tp[(tp.outcome == o) & (tp.model == "Logistic")].set_index("SEQN").loc[test.SEQN].p.values
    pm = m[m.outcome == o].sort_values("idx").p_yes.values
    prev = y.mean()
    for t in ths:
        def nb(prob):
            pred = (prob >= t).astype(int)
            tp_ = ((pred == 1) & (y == 1)).sum(); fp = ((pred == 1) & (y == 0)).sum()
            return tp_ / len(y) - fp / len(y) * t / (1 - t)
        rows.append(dict(outcome=o, threshold=t, treat_all=prev - (1 - prev) * t / (1 - t),
                         treat_none=0.0, Logistic=nb(pl), Qwen_raw=nb(p), Qwen_Platt=nb(pc), Muse=nb(pm)))
pd.DataFrame(rows).to_csv("v2_dca.csv", index=False)
print(pd.read_csv("v2_dca.csv").round(3).head(12).to_string(index=False))

# subgroup CIs (bootstrap within subgroup for balanced accuracy and positive rate)
sg = pd.read_csv("v2_subgroups.csv")
rows = []
for o in ["HTN", "DIAB", "DEPR"]:
    test = pd.read_csv(f"test300_v2_{o}.csv").reset_index(drop=True)
    test["qwen"] = q[(q.outcome == o) & (q.prompt == "basic")].sort_values("idx").pred.values
    test["muse"] = m[m.outcome == o].sort_values("idx").pred.values
    test["ageg"] = pd.cut(test.RIDAGEYR, [17, 40, 60, 80])
    for g, gg in test.groupby("ageg", observed=True):
        y = gg[o].values.astype(int)
        for name in ["qwen", "muse"]:
            pred = gg[name].values
            bs = []
            for _ in range(1000):
                i = rng.integers(0, len(y), len(y))
                if len(set(y[i])) < 2: continue
                bs.append(balanced_accuracy_score(y[i], pred[i]))
            rows.append(dict(outcome=o, age=str(g), model=name, n=len(gg), true_rate=round(y.mean(), 3),
                             pred_rate=round(pred.mean(), 3), bacc=round(balanced_accuracy_score(y, pred), 3),
                             bacc_lo=round(np.percentile(bs, 2.5), 3), bacc_hi=round(np.percentile(bs, 97.5), 3)))
pd.DataFrame(rows).to_csv("v2_subgroup_ci.csv", index=False)
print("\nsubgroup CI saved")
