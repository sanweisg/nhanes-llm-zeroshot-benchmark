import pandas as pd, numpy as np
from sklearn.metrics import accuracy_score, balanced_accuracy_score, roc_auc_score, brier_score_loss
from sklearn.linear_model import LogisticRegression
from sklearn.ensemble import RandomForestClassifier
from sklearn.preprocessing import OneHotEncoder, StandardScaler
from sklearn.compose import ColumnTransformer
from sklearn.pipeline import Pipeline
import xgboost as xgb, lightgbm as lgb

df = pd.read_csv("rep2021/nhanes_analytic_2021_v2.csv")
test = pd.read_csv("test300_v2_DIAB.csv")
test = test[test.LBXGH.notna()].reset_index(drop=True)
num = ["RIDAGEYR","SEX","INDFMPIR","BMXBMI","BMXWAIST","LBXGH","SMOKE_CUR"]; cat = ["RIDRETH1","EDU"]; feats = num + cat
d = df.dropna(subset=feats + ["DIAB", "WTMEC2YR"]).reset_index(drop=True)
tr = d[~d.SEQN.isin(test.SEQN)].reset_index(drop=True)
te = d.set_index("SEQN").loc[test.SEQN].reset_index(drop=True)
Xtr = tr[feats]; ytr = tr["DIAB"].astype(int).values; Xte = te[feats]; yte = te["DIAB"].astype(int).values
pre = ColumnTransformer([("num", StandardScaler(), num), ("cat", OneHotEncoder(handle_unknown="ignore"), cat)])
models = {"Logistic": Pipeline([("pre", pre), ("clf", LogisticRegression(max_iter=5000))]),
          "Random forest": Pipeline([("pre", pre), ("clf", RandomForestClassifier(n_estimators=300, max_depth=8, min_samples_leaf=20, random_state=42, n_jobs=-1))]),
          "XGBoost": Pipeline([("pre", pre), ("clf", xgb.XGBClassifier(n_estimators=300, max_depth=4, learning_rate=0.05, subsample=0.8, colsample_bytree=0.8, eval_metric="logloss", random_state=42, n_jobs=4))]),
          "LightGBM": Pipeline([("pre", pre), ("clf", lgb.LGBMClassifier(n_estimators=300, max_depth=4, learning_rate=0.05, subsample=0.8, colsample_bytree=0.8, random_state=42, verbose=-1))])}
rows = []; preds = []
for name, m in models.items():
    m.fit(Xtr, ytr); p = m.predict_proba(Xte)[:, 1]
    rows.append(dict(outcome="DIAB", model=name, n=len(yte), acc=accuracy_score(yte, (p >= 0.5).astype(int)),
                     bacc=balanced_accuracy_score(yte, (p >= 0.5).astype(int)), auc=roc_auc_score(yte, p),
                     brier=brier_score_loss(yte, p), yes_rate=(p >= 0.5).mean()))
    preds.append(pd.DataFrame({"model": name, "SEQN": test.SEQN.values, "y": yte, "p": p}))
pd.DataFrame(rows).to_csv("traditional_hba1c.csv", index=False)
pd.concat(preds).to_csv("traditional_hba1c_pred.csv", index=False)
print(pd.DataFrame(rows).round(3).to_string(index=False))
print("n", len(yte), "pos", int(yte.sum()))
