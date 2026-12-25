import pandas as pd, numpy as np

df = pd.read_csv("rep2021/nhanes_analytic_2021_v2.csv")
feats = ["RIDAGEYR","SEX","RIDRETH1","EDU","INDFMPIR","BMXBMI","BMXWAIST","SMOKE_CUR"]
rows = []
for o in ["HTN","DIAB","DEPR"]:
    s = df.dropna(subset=feats + [o, "WTMEC2YR"]).copy()
    w = s.WTMEC2YR
    def wm(x): return np.average(x, weights=w)
    def wp(mask): return np.average(mask.astype(float), weights=w) * 100
    rows.append(dict(outcome=o, n=len(s), age=wm(s.RIDAGEYR), female=wp(s.SEX == 1),
        nhw=wp(s.RIDRETH1 == 3), nhb=wp(s.RIDRETH1 == 4), mexam=wp(s.RIDRETH1 == 1),
        other=wp(~s.RIDRETH1.isin([1,3,4])), college=wp(s.EDU.isin([4,5])), pir=wm(s.INDFMPIR),
        bmi=wm(s.BMXBMI), waist=wm(s.BMXWAIST), smoke=wp(s.SMOKE_CUR == 1),
        prev_w=wp(s[o] == 1), prev_unw=s[o].mean() * 100))
t = pd.DataFrame(rows); t.to_csv("table1_characteristics_v2.csv", index=False)
print(t.round(1).to_string(index=False))

# Muse token stats and finish
m = pd.read_csv("llm_v2_muse.csv")
print(m.groupby("outcome")["max_tokens"].value_counts().to_dict())
print("muse token length cols:", [c for c in m.columns])
