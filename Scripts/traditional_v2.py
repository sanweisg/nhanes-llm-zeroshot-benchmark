import pandas as pd, numpy as np, warnings
from sklearn.metrics import accuracy_score, balanced_accuracy_score, roc_auc_score, brier_score_loss, matthews_corrcoef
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

def metrics(y, p, w, pred=None):
    pred = (p >= 0.5).astype(int) if pred is None else pred
    tp = ((pred == 1) & (y == 1)).sum(); tn = ((pred == 0) & (y == 0)).sum()
    fp = ((pred == 1) & (y == 0)).sum(); fn = ((pred == 0) & (y == 1)).sum()
    sens = tp/(tp+fn) if tp+fn else np.nan; spec = tn/(tn+fp) if tn+fp else np.nan
    ppv = tp/(tp+fp) if tp+fp else np.nan; npv = tn/(tn+fn) if tn+fn else np.nan
    return dict(acc=accuracy_score(y, pred), bacc=balanced_accuracy_score(y, pred),
                auc=roc_auc_score(y, p), auc_w=roc_auc_score(y, p, sample_weight=w),
                brier=brier_score_loss(y, p), sens=sens, spec=spec, ppv=ppv, npv=npv,
                mcc=matthews_corrcoef(y, pred), yes_rate=pred.mean(), true_rate=y.mean())

rows = []
preds = []
for o in ["HTN","DIAB","DEPR"]:
    test = pd.read_csv(f"test300_v2_{o}.csv")
    d = df.dropna(subset=feats + [o, "WTMEC2YR"]).reset_index(drop=True)
    tr = d.index[~d.SEQN.isin(test.SEQN)]
    te = d.index[d.SEQN.isin(test.SEQN)]
    Xtr = d.loc[tr, feats]; ytr = d.loc[tr, o].astype(int).values
    Xte = d.loc[te, feats]; yte = d.loc[te, o].astype(int).values
    wte = d.loc[te, "WTMEC2YR"].values
    assert len(te) == 300
    pre = ColumnTransformer([("num", StandardScaler(), num), ("cat", OneHotEncoder(handle_unknown="ignore"), cat)])
    models = {
        "Logistic": Pipeline([("pre", pre), ("clf", LogisticRegression(max_iter=5000))]),
        "Random forest": Pipeline([("pre", pre), ("clf", RandomForestClassifier(n_estimators=300, max_depth=8, min_samples_leaf=20, random_state=42, n_jobs=-1))]),
        "XGBoost": Pipeline([("pre", pre), ("clf", xgb.XGBClassifier(n_estimators=300, max_depth=4, learning_rate=0.05, subsample=0.8, colsample_bytree=0.8, eval_metric="logloss", random_state=42, n_jobs=4))]),
        "LightGBM": Pipeline([("pre", pre), ("clf", lgb.LGBMClassifier(n_estimators=300, max_depth=4, learning_rate=0.05, subsample=0.8, colsample_bytree=0.8, random_state=42, verbose=-1))]),
    }
    for name, m in models.items():
        m.fit(Xtr, ytr)
        p = m.predict_proba(Xte)[:, 1]
        rows.append(dict(outcome=o, model=name, **metrics(yte, p, wte)))
        preds.append(pd.DataFrame({'outcome': o, 'model': name, 'SEQN': d.loc[te, 'SEQN'].values, 'y': yte, 'p': p, 'w': wte}))
    # all-negative baseline
    rows.append(dict(outcome=o, model="All-negative", **metrics(yte, np.zeros(len(yte)), wte, pred=np.zeros(len(yte), int))))
    # deterministic HbA1c rule (uses LBXGH; not a model feature)
    if o == "DIAB":
        hb = d.loc[te, "LBXGH"].values
        rule = ((hb >= 6.5)).astype(int)
        rows.append(dict(outcome=o, model="HbA1c >= 6.5 rule", **metrics(yte, rule.astype(float), wte, pred=rule)))
        rule2 = ((hb >= 6.5) | (d.loc[te, "DIQ010"].values == 1)).astype(int)
        rows.append(dict(outcome=o, model="HbA1c or self-report rule", **metrics(yte, rule2.astype(float), wte, pred=rule2)))

pd.concat(preds).to_csv('traditional_v2_pred.csv', index=False)
res = pd.DataFrame(rows)
res.to_csv("traditional_baselines_v2.csv", index=False)
pd.set_option("display.width", 260)
print(res.round(3).to_string(index=False))


