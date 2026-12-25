import pandas as pd, numpy as np
from sklearn.metrics import balanced_accuracy_score

q = pd.read_csv("llm_v2_qwen4.csv"); m = pd.read_csv("llm_v2_muse.csv")
rng = np.random.default_rng(7)
rows = []
for o in ["HTN", "DIAB", "DEPR"]:
    test = pd.read_csv(f"test300_v2_{o}.csv").reset_index(drop=True)
    test["qwen"] = q[(q.outcome == o) & (q.prompt == "basic")].sort_values("idx").pred.values
    test["muse"] = m[m.outcome == o].sort_values("idx").pred.values
    test["race"] = test.RIDRETH1.map({1: "Mexican American", 2: "Other Hispanic", 3: "Non-Hispanic White", 4: "Non-Hispanic Black", 5: "Other"})
    test["edu3"] = np.where(test.EDU <= 2, "<High school", np.where(test.EDU == 3, "High school", "Some college+"))
    test["sex"] = test.SEX.map({0: "Male", 1: "Female"})
    for col in ["sex", "race", "edu3"]:
        for g, gg in test.groupby(col):
            y = gg[o].values.astype(int)
            for name in ["qwen", "muse"]:
                pred = gg[name].values
                bs = []
                for _ in range(500):
                    i = rng.integers(0, len(y), len(y))
                    if len(set(y[i])) < 2: continue
                    bs.append(balanced_accuracy_score(y[i], pred[i]))
                rows.append(dict(outcome=o, variable=col, level=g, model=name, n=len(gg),
                                 observed=round(y.mean(), 3), pred_rate=round(pred.mean(), 3),
                                 bacc=round(balanced_accuracy_score(y, pred), 3) if len(set(y)) > 1 else np.nan,
                                 bacc_lo=round(np.percentile(bs, 2.5), 3) if bs else np.nan,
                                 bacc_hi=round(np.percentile(bs, 97.5), 3) if bs else np.nan))
r = pd.DataFrame(rows); r.to_csv("v2_fairness.csv", index=False)
print(r.to_string(index=False))

cost = pd.DataFrame([
 dict(model="Qwen4-35B-A3B (IQ4_XS)", calls=2700, total_seconds=2446, sec_per_call=round(2446/2700, 2), notes="3 prompts x 3 outcomes x 300; temp 0; max_tokens 4; port 8080"),
 dict(model="Qwen4-35B-A3B calibration sample", calls=900, total_seconds=718, sec_per_call=round(718/900, 2), notes="basic prompt; 300 per outcome from training set"),
 dict(model="Muse-Glimmer-1.5-30B (Q3_K_XL, reasoning low)", calls=900, total_seconds=24529, sec_per_call=round(24529/900, 2), notes="basic prompt; 3 outcomes x 300; max_tokens 600 (1 retry at 900); port 8081"),
 dict(model="GPU memory (llama-server, Muse Q3_K_XL)", calls=np.nan, total_seconds=np.nan, sec_per_call=np.nan, notes="nvidia-smi 11,143 MiB / 12,282 MiB"),
])
cost.to_csv("v2_cost.csv", index=False)
print(cost.to_string(index=False))
