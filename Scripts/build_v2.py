import pandas as pd, numpy as np
from sklearn.model_selection import train_test_split

D = {f: pd.read_sas(f"rep2021/{f}.xpt") for f in ["DEMO_L","BPXO_L","BMX_L","GHB_L","DIQ_L","DPQ_L","BPQ_L","SMQ_L"]}
demo = D["DEMO_L"][["SEQN","RIDAGEYR","RIAGENDR","RIDRETH1","DMDEDUC2","INDFMPIR","WTMEC2YR","SDMVPSU","SDMVSTRA"]]
bpx = D["BPXO_L"][["SEQN"]+[f"BPXOSY{i}" for i in (1,2,3)]+[f"BPXODI{i}" for i in (1,2,3)]].copy()
bpx["SBP"] = bpx[[f"BPXOSY{i}" for i in (1,2,3)]].mean(axis=1)
bpx["DBP"] = bpx[[f"BPXODI{i}" for i in (1,2,3)]].mean(axis=1)
bmx = D["BMX_L"][["SEQN","BMXBMI","BMXWAIST"]]
ghb = D["GHB_L"][["SEQN","LBXGH"]]
diq = D["DIQ_L"][["SEQN","DIQ010"]]
bpq = D["BPQ_L"][["SEQN","BPQ150"]]
smq = D["SMQ_L"][["SEQN","SMQ020","SMQ040"]]
dpq = D["DPQ_L"][["SEQN"]+[f"DPQ0{i}0" for i in range(1,10)]].copy()
items = [f"DPQ0{i}0" for i in range(1,10)]
x = dpq[items].replace({7: np.nan, 9: np.nan})
complete = x.notna().all(axis=1)
dpq["PHQ9"] = x.sum(axis=1).where(complete)
dpq["PHQ9_COMPLETE"] = complete.astype(int)

df = (demo.merge(bpx[["SEQN","SBP","DBP"]], on="SEQN")
          .merge(bmx, on="SEQN").merge(ghb, on="SEQN").merge(diq, on="SEQN")
          .merge(bpq, on="SEQN").merge(smq, on="SEQN").merge(dpq[["SEQN","PHQ9","PHQ9_COMPLETE"]], on="SEQN"))
df = df[df.RIDAGEYR >= 18].copy()
df["SEX"] = df.RIAGENDR.map({1: 0, 2: 1})
df["EDU"] = df.DMDEDUC2.where(df.DMDEDUC2 <= 5)
# current smoking: every day or some days; never/former = 0
df["SMOKE_CUR"] = np.where(df.SMQ020 == 1, np.where(df.SMQ040.isin([1,2]), 1, np.where(df.SMQ040 == 3, 0, np.nan)),
                    np.where(df.SMQ020 == 2, 0, np.nan))
df["HTN"] = ((df.SBP >= 130) | (df.DBP >= 80) | (df.BPQ150 == 1)).astype(float)
df.loc[df.SBP.isna() & df.DBP.isna() & df.BPQ150.isna(), "HTN"] = np.nan
df["DIAB"] = ((df.LBXGH >= 6.5) | (df.DIQ010 == 1)).astype(float)
df.loc[df.LBXGH.isna() & df.DIQ010.isna(), "DIAB"] = np.nan
df["DEPR"] = (df.PHQ9 >= 10).astype(float)
df.loc[df.PHQ9.isna(), "DEPR"] = np.nan
df.to_csv("rep2021/nhanes_analytic_2021_v2.csv", index=False)

feats = ["RIDAGEYR","SEX","RIDRETH1","EDU","INDFMPIR","BMXBMI","BMXWAIST","SMOKE_CUR"]
for o in ["HTN","DIAB","DEPR"]:
    d = df.dropna(subset=feats + [o, "WTMEC2YR"]).reset_index(drop=True)
    tr, te = train_test_split(np.arange(len(d)), test_size=300, random_state=42, stratify=d[o].values)
    d.iloc[te].to_csv(f"test300_v2_{o}.csv", index=False)
    print(o, "N=", len(d), "test n=", len(te), "test pos=", int(d.iloc[te][o].sum()),
          "wprev=%.3f" % np.average(d[o], weights=d.WTMEC2YR), "unw=%.3f" % d[o].mean())
print("smoke current weighted", round(np.average(df.SMOKE_CUR.dropna(), weights=df.loc[df.SMOKE_CUR.notna(),"WTMEC2YR"])*100,1))
print("saved v2")
