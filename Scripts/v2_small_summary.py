import pandas as pd, numpy as np
from sklearn.metrics import roc_auc_score, balanced_accuracy_score, brier_score_loss, accuracy_score

rng = np.random.default_rng(7)
rows = []
for f, name in [("llm_v2_qwen3_8b.csv", "Qwen3-8B"), ("llm_v2_llama31_8b.csv", "Llama-3.1-8B-Instruct")]:
    d = pd.read_csv(f)
    for o in ["HTN", "DIAB", "DEPR"]:
        test = pd.read_csv(f"test300_v2_{o}.csv"); y = test[o].values.astype(int)
        s = d[d.outcome == o].sort_values("idx")
        p = s.p_yes.values; pred = s.pred.values
        aucs = []
        for _ in range(2000):
            i = rng.integers(0, len(y), len(y))
            if len(set(y[i])) < 2: continue
            aucs.append(roc_auc_score(y[i], p[i]))
        rows.append(dict(model=name, outcome=o, n=len(y), auc=roc_auc_score(y, p), auc_lo=np.percentile(aucs, 2.5), auc_hi=np.percentile(aucs, 97.5),
                         acc=accuracy_score(y, pred), bacc=balanced_accuracy_score(y, pred), brier=brier_score_loss(y, p),
                         yes_rate=pred.mean(), true_rate=y.mean()))
r = pd.DataFrame(rows); r.to_csv("v2_small_models_summary.csv", index=False)
print(r.round(3).to_string(index=False))
