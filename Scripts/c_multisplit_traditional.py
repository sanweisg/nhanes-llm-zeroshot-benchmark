import pandas as pd, numpy as np
from sklearn.model_selection import train_test_split
from sklearn.metrics import roc_auc_score, balanced_accuracy_score, brier_score_loss
from sklearn.linear_model import LogisticRegression
from sklearn.ensemble import RandomForestClassifier
from sklearn.preprocessing import OneHotEncoder, StandardScaler
from sklearn.compose import ColumnTransformer
from sklearn.pipeline import Pipeline
import xgboost as xgb, lightgbm as lgb

df = pd.read_csv("rep2021/nhanes_analytic_2021_v2.csv")
num = ["RIDAGEYR","SEX","INDFMPIR","BMXBMI","BMXWAIST","SMOKE_CUR"]
cat = ["RIDRETH1","EDU"]; feats = num + cat
seeds = list(range(20))
rows = []
for o in ["HTN","DIAB","DEPR"]:
    d = df.dropna(subset=feats + [o, "WTMEC2YR"]).reset_index(drop=True)
    y = d[o].astype(int).values
    for seed in seeds:
        tr, te = train_test_split(np.arange(len(d)), test_size=300, random_state=seed, stratify=y)
        pre = ColumnTransformer([("num", StandardScaler(), num), ("cat", OneHotEncoder(handle_unknown="ignore"), cat)])
        models = {
            "Logistic": Pipeline([("pre", pre), ("clf", LogisticRegression(max_iter=5000))]),
            "Random forest": Pipeline([("pre", pre), ("clf", RandomForestClassifier(n_estimators=300, max_depth=8, min_samples_leaf=20, random_state=42, n_jobs=2))]),
            "XGBoost": Pipeline([("pre", pre), ("clf", xgb.XGBClassifier(n_estimators=300, max_depth=4, learning_rate=0.05, subsample=0.8, colsample_bytree=0.8, eval_metric="logloss", random_state=42, n_jobs=2))]),
            "LightGBM": Pipeline([("pre", pre), ("clf", lgb.LGBMClassifier(n_estimators=300, max_depth=4, learning_rate=0.05, subsample=0.8, colsample_bytree=0.8, random_state=42, verbose=-1, n_jobs=2))]),
        }
        for name, m in models.items():
            m.fit(d.loc[tr, feats], y[tr])
            p = m.predict_proba(d.loc[te, feats])[:, 1]
            rows.append(dict(outcome=o, model=name, seed=seed, auc=roc_auc_score(y[te], p),
                             bacc=balanced_accuracy_score(y[te], (p >= 0.5).astype(int)), brier=brier_score_loss(y[te], p)))
    print(o, "done", flush=True)
d = pd.DataFrame(rows); d.to_csv("v2_multisplit_traditional.csv", index=False)
agg = d.groupby(["outcome", "model"]).agg(auc_mean=("auc","mean"), auc_sd=("auc","std"), auc_min=("auc","min"), auc_max=("auc","max"),
                                          bacc_mean=("bacc","mean"), brier_mean=("brier","mean")).reset_index()
agg.to_csv("v2_multisplit_traditional_agg.csv", index=False)
print(agg.round(3).to_string(index=False))
