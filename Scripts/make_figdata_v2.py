import pandas as pd, numpy as np

ci = pd.read_csv("v2_auc_ci.csv")
rows = []
for _, r in ci.iterrows():
    rows.append(dict(outcome=r.outcome, model="Logistic", auc=r.logistic, lo=r.logistic_lo, hi=r.logistic_hi))
    rows.append(dict(outcome=r.outcome, model="Qwen4-35B", auc=r.qwen, lo=r.qwen_lo, hi=r.qwen_hi))
    rows.append(dict(outcome=r.outcome, model="Muse-30B reasoning", auc=r.muse, lo=r.muse_lo, hi=r.muse_hi))
pd.DataFrame(rows).to_csv("fig1_auc_v2.csv", index=False)

s = pd.read_csv("v2_main_summary.csv")
q = s[s.model.str.startswith("Qwen4-35B")].copy()
q["prompt"] = q.model.str.extract(r"\((.*)\)")
q[["outcome", "prompt", "auc", "bacc", "brier", "yes_rate"]].to_csv("fig2_prompt_v2.csv", index=False)

rows = []
for o in ["HTN", "DIAB", "DEPR"]:
    t = s[s.outcome == o]
    rows.append(dict(outcome=o, group="Observed prevalence", rate=pd.read_csv(f"test300_v2_{o}.csv")[o].mean()))
    rows.append(dict(outcome=o, group="Qwen4-35B basic", rate=t[t.model == "Qwen4-35B (basic)"].yes_rate.iloc[0]))
    rows.append(dict(outcome=o, group="Muse-30B reasoning", rate=t[t.model == "Muse-30B (reasoning)"].yes_rate.iloc[0]))
pd.DataFrame(rows).to_csv("fig3_posrate_v2.csv", index=False)

sg = pd.read_csv("v2_subgroups.csv")
a = sg[sg.group == "ageg"].copy()
a["age_label"] = a.level.replace({"(17, 40]": "18-40", "(40, 60]": "41-60", "(60, 80]": "61-80"})
rows = []
for _, r in a.iterrows():
    rows.append(dict(outcome=r.outcome, age=r.age_label, series=r.model, rate=r.pred_rate))
    if r.model == "qwen":
        rows.append(dict(outcome=r.outcome, age=r.age_label, series="Observed", rate=r.true_rate))
pd.DataFrame(rows).drop_duplicates().to_csv("fig4_age_v2.csv", index=False)
print("fig data v2 saved")
print(pd.read_csv("fig1_auc_v2.csv").round(3).to_string(index=False))

