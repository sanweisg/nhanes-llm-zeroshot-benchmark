import pandas as pd, numpy as np
from sklearn.model_selection import StratifiedKFold
from sklearn.linear_model import LogisticRegression
from sklearn.ensemble import RandomForestClassifier
from sklearn.preprocessing import OneHotEncoder, StandardScaler
from sklearn.compose import ColumnTransformer
from sklearn.pipeline import Pipeline
import xgboost as xgb, lightgbm as lgb

df = pd.read_csv("rep2021/nhanes_analytic_2021_v2.csv")
num = ["RIDAGEYR","SEX","INDFMPIR","BMXBMI","BMXWAIST","SMOKE_CUR"]
cat = ["RIDRETH1","EDU"]
feats = num + cat

preds = []
for o in ["HTN","DIAB","DEPR"]:
    d = df.dropna(subset=feats + [o, "WTMEC2YR"]).reset_index(drop=True)
    y = d[o].astype(int).values
    skf = StratifiedKFold(n_splits=5, shuffle=True, random_state=42)
    for fold, (tr, te) in enumerate(skf.split(d, y)):
        pre = ColumnTransformer([("num", StandardScaler(), num), ("cat", OneHotEncoder(handle_unknown="ignore"), cat)])
        models = {
            "Logistic": Pipeline([("pre", pre), ("clf", LogisticRegression(max_iter=5000))]),
            "Random forest": Pipeline([("pre", pre), ("clf", RandomForestClassifier(n_estimators=300, max_depth=8, min_samples_leaf=20, random_state=42, n_jobs=-1))]),
            "XGBoost": Pipeline([("pre", pre), ("clf", xgb.XGBClassifier(n_estimators=300, max_depth=4, learning_rate=0.05, subsample=0.8, colsample_bytree=0.8, eval_metric="logloss", random_state=42, n_jobs=4))]),
            "LightGBM": Pipeline([("pre", pre), ("clf", lgb.LGBMClassifier(n_estimators=300, max_depth=4, learning_rate=0.05, subsample=0.8, colsample_bytree=0.8, random_state=42, verbose=-1))]),
        }
        for name, m in models.items():
            m.fit(d.loc[tr, feats], y[tr])
            p = m.predict_proba(d.loc[te, feats])[:, 1]
            preds.append(pd.DataFrame({"outcome": o, "model": name, "fold": fold, "SEQN": d.loc[te, "SEQN"].values, "y": y[te], "p": p, "w": d.loc[te, "WTMEC2YR"].values}))
        print(o, "fold", fold, "done", flush=True)
out = pd.concat(preds)
out.to_csv("traditional_oof_fullsample.csv", index=False)
print("saved", len(out))
