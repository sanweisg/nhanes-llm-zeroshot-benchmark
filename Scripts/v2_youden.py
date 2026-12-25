import pandas as pd, numpy as np
from sklearn.metrics import balanced_accuracy_score
from sklearn.linear_model import LogisticRegression
from sklearn.ensemble import RandomForestClassifier
from sklearn.preprocessing import OneHotEncoder, StandardScaler
from sklearn.compose import ColumnTransformer
from sklearn.pipeline import Pipeline
import xgboost as xgb, lightgbm as lgb

df = pd.read_csv("rep2021/nhanes_analytic_2021_v2.csv")
num = ["RIDAGEYR","SEX","INDFMPIR","BMXBMI","BMXWAIST","SMOKE_CUR"]; cat = ["RIDRETH1","EDU"]; feats = num + cat
q = pd.read_csv("llm_v2_qwen4.csv"); m = pd.read_csv("llm_v2_muse.csv"); cal = pd.read_csv("llm_v2_qwen_cal.csv")

def youden(y, p):
    ths = np.unique(p); best = (0.5, -1)
    for t in ths:
        b = balanced_accuracy_score(y, (p >= t).astype(int))
        if b > best[1]: best = (t, b)
    return best

rows = []
for o in ["HTN","DIAB","DEPR"]:
    test = pd.read_csv(f"test300_v2_{o}.csv").reset_index(drop=True)
    yte = test[o].values.astype(int)
    d = df.dropna(subset=feats + [o, "WTMEC2YR"]).reset_index(drop=True)
    tr = d[~d.SEQN.isin(test.SEQN)].reset_index(drop=True)
    te = d.set_index("SEQN").loc[test.SEQN].reset_index(drop=True)
    Xtr = tr[feats]; ytr = tr[o].astype(int).values; Xte = te[feats]
    pre = ColumnTransformer([("num", StandardScaler(), num), ("cat", OneHotEncoder(handle_unknown="ignore"), cat)])
    models = {"Logistic": Pipeline([("pre", pre), ("clf", LogisticRegression(max_iter=5000))]),
              "Random forest": Pipeline([("pre", pre), ("clf", RandomForestClassifier(n_estimators=300, max_depth=8, min_samples_leaf=20, random_state=42, n_jobs=-1))]),
              "XGBoost": Pipeline([("pre", pre), ("clf", xgb.XGBClassifier(n_estimators=300, max_depth=4, learning_rate=0.05, subsample=0.8, colsample_bytree=0.8, eval_metric="logloss", random_state=42, n_jobs=4))]),
              "LightGBM": Pipeline([("pre", pre), ("clf", lgb.LGBMClassifier(n_estimators=300, max_depth=4, learning_rate=0.05, subsample=0.8, colsample_bytree=0.8, random_state=42, verbose=-1))])}
    for name, mm in models.items():
        mm.fit(Xtr, ytr); ptr = mm.predict_proba(Xtr)[:,1]; pte = mm.predict_proba(Xte)[:,1]
        t, b = youden(ytr, ptr)
        rows.append(dict(outcome=o, model=name, youden_thr=round(t,3), train_youden_bacc=round(b,3),
                         test_bacc_youden=round(balanced_accuracy_score(yte, (pte >= t).astype(int)),3),
                         test_yes_youden=round((pte >= t).mean(),3)))
    s = q[(q.outcome == o) & (q.prompt == "basic")].sort_values("idx"); c = cal[cal.outcome == o]
    t, b = youden(c["true"].values, c.p_yes.values)
    rows.append(dict(outcome=o, model="Qwen4-35B (basic)", youden_thr=round(t,3), train_youden_bacc=round(b,3),
                     test_bacc_youden=round(balanced_accuracy_score(yte, (s.p_yes.values >= t).astype(int)),3),
                     test_yes_youden=round((s.p_yes.values >= t).mean(),3)))
    s = m[m.outcome == o].sort_values("idx")
    rows.append(dict(outcome=o, model="Muse-30B (reasoning)", youden_thr=0.5, train_youden_bacc=np.nan,
                     test_bacc_youden=round(balanced_accuracy_score(yte, s.pred.values),3), test_yes_youden=round(s.pred.mean(),3)))
r = pd.DataFrame(rows); r.to_csv("v2_youden.csv", index=False)
print(r.round(3).to_string(index=False))
