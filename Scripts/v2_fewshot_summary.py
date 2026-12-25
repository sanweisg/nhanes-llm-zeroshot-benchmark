import pandas as pd, numpy as np
from sklearn.metrics import roc_auc_score, balanced_accuracy_score, brier_score_loss

q = pd.read_csv("llm_v2_qwen4.csv")
fs = pd.read_csv("llm_v2_fewshot_stability.csv")
rows = []
for o in ["HTN", "DIAB", "DEPR"]:
    test = pd.read_csv(f"test300_v2_{o}.csv"); y = test[o].values.astype(int)
    orig = q[(q.outcome == o) & (q.prompt == "fewshot")].sort_values("idx")
    sets = {"seed42 (main)": orig}
    for es in ["s101", "s202"]:
        sets[es] = fs[(fs.outcome == o) & (fs.exampleset == es)].sort_values("idx")
    for name, s in sets.items():
        rows.append(dict(outcome=o, exampleset=name, n=len(s), auc=roc_auc_score(y, s.p_yes.values),
                         bacc=balanced_accuracy_score(y, s.pred.values), brier=brier_score_loss(y, s.p_yes.values),
                         yes_rate=s.pred.mean(), parse_ok=(s.finish_reason == "stop").mean()))
d = pd.DataFrame(rows)
d.to_csv("v2_fewshot_stability_summary.csv", index=False)
print(d.round(3).to_string(index=False))
agg = d.groupby("outcome").agg(auc_mean=("auc", "mean"), auc_sd=("auc", "std"), auc_min=("auc", "min"), auc_max=("auc", "max"),
                               bacc_mean=("bacc", "mean"), bacc_sd=("bacc", "std"), yes_mean=("yes_rate", "mean"), yes_sd=("yes_rate", "std"))
agg.to_csv("v2_fewshot_stability_agg.csv")
print(agg.round(3).to_string())
# consistency of answers across sets
for o in ["HTN", "DIAB", "DEPR"]:
    test = pd.read_csv(f"test300_v2_{o}.csv")
    a = q[(q.outcome == o) & (q.prompt == "fewshot")].sort_values("idx").pred.values
    b = fs[(fs.outcome == o) & (fs.exampleset == "s101")].sort_values("idx").pred.values
    c = fs[(fs.outcome == o) & (fs.exampleset == "s202")].sort_values("idx").pred.values
    print(o, "all three agree", round(np.mean((a == b) & (b == c)), 3), "s42 vs s101", round(np.mean(a == b), 3))
