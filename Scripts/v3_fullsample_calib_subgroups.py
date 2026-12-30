# -*- coding: utf-8 -*-
"""v3 additions: full-sample calibration and subgroups; external calibration transfer."""
import numpy as np, pandas as pd
from sklearn.linear_model import LogisticRegression
from sklearn.metrics import roc_auc_score, brier_score_loss, balanced_accuracy_score
from scipy.special import logit, expit
from sklearn.model_selection import KFold

df = pd.read_csv("rep2021/nhanes_analytic_2021_v2.csv")
q = pd.read_csv("llm_fullsample_qwen4.csv")
oof = pd.read_csv("traditional_oof_fullsample.csv")
feats = ["RIDAGEYR", "SEX", "RIDRETH1", "EDU", "INDFMPIR", "BMXBMI", "BMXWAIST", "SMOKE_CUR"]
eps = 1e-6
cal_rows, sg_rows = [], []
for o in ["HTN", "DIAB", "DEPR"]:
    d = df.dropna(subset=feats + [o, "WTMEC2YR"]).reset_index(drop=True)
    y = d[o].astype(int).values
    qs = q[q.outcome == o].set_index("SEQN").loc[d.SEQN]
    p = np.clip(qs.p_yes.values, eps, 1 - eps)
    lg = oof[(oof.outcome == o) & (oof.model == "Logistic")].set_index("SEQN").loc[d.SEQN].p.values
    # in-sample calibration slope/intercept on logit
    for name, pr in [("Qwen4-35B", p), ("Logistic", np.clip(lg, eps, 1 - eps))]:
        lr = LogisticRegression(max_iter=2000).fit(logit(pr).reshape(-1, 1), y)
        slope = lr.coef_[0][0]; inter = lr.intercept_[0]
        # 5-fold out-of-fold Platt
        kf = KFold(5, shuffle=True, random_state=42); pc = np.zeros(len(y))
        for tr, te in kf.split(pr):
            m = LogisticRegression(max_iter=2000).fit(logit(pr[tr]).reshape(-1, 1), y[tr])
            pc[te] = m.predict_proba(logit(pr[te]).reshape(-1, 1))[:, 1]
        cal_rows.append(dict(outcome=o, model=name, n=len(y), brier_raw=brier_score_loss(y, pr),
                             brier_cv_platt=brier_score_loss(y, pc), cal_slope=slope, cal_intercept=inter,
                             auc=roc_auc_score(y, pr), bacc=balanced_accuracy_score(y, (pr >= 0.5).astype(int)),
                             yes_rate=float((pr >= 0.5).mean()), true_rate=float(y.mean())))
    # subgroups
    d["_p"] = p; d["_lg"] = lg; d["_y"] = y
    d["ageg"] = pd.cut(d.RIDAGEYR, [17, 40, 60, 80], labels=["20–40", "41–60", "61–80"])
    d["edug"] = d.EDU.map({1: "<High school", 2: "<High school", 3: "High school", 4: "Some college+", 5: "Some college+"})
    d["race"] = d.RIDRETH1.map({1: "Mexican American", 2: "Other Hispanic", 3: "Non-Hispanic White", 4: "Non-Hispanic Black", 5: "Other"})
    d["sex"] = d.SEX.map({0: "Male", 1: "Female"})
    for var in ["sex", "ageg", "edug", "race"]:
        for lv, g in d.groupby(var, observed=True):
            if g._y.nunique() < 2:
                continue
            sg_rows.append(dict(outcome=o, variable=var, level=str(lv), n=len(g), events=int(g._y.sum()),
                                auc_qwen=roc_auc_score(g._y, g._p), auc_logistic=roc_auc_score(g._y, g._lg),
                                bacc_qwen=balanced_accuracy_score(g._y, (g._p >= 0.5).astype(int)),
                                bacc_logistic=balanced_accuracy_score(g._y, (g._lg >= 0.5).astype(int)),
                                yes_qwen=float((g._p >= 0.5).mean()), observed=float(g._y.mean())))
pd.DataFrame(cal_rows).to_csv("v3_fullsample_calibration.csv", index=False)
pd.DataFrame(sg_rows).to_csv("v3_fullsample_subgroups.csv", index=False)
print(pd.DataFrame(cal_rows).round(3).to_string(index=False))

# ---- external calibration transfer: Platt fitted on the 2021-2023 calibration sample, applied to 2017-2018
cal = pd.read_csv("llm_v2_qwen_cal.csv")
ext = pd.read_csv("llm_external_2017_qwen4.csv")
tr = pd.read_csv("external_2017_traditional_pred.csv")
rows = []
for o in ["HTN", "DIAB", "DEPR"]:
    c = cal[cal.outcome == o]
    lr = LogisticRegression(max_iter=2000).fit(logit(np.clip(c.p_yes.values, eps, 1 - eps)).reshape(-1, 1), c.true.values)
    e = ext[ext.outcome == o].sort_values("idx")
    pe = np.clip(e.p_yes.values, eps, 1 - eps)
    y = e.true.values
    pe_cal = lr.predict_proba(logit(pe).reshape(-1, 1))[:, 1]
    lg = tr[(tr.outcome == o) & (tr.model == "Logistic")].set_index("SEQN")
    # external test rows are in the same order as test300_2017_<o>.csv
    t17 = pd.read_csv(f"test300_2017_{o}.csv")
    p_lg = lg.loc[t17.SEQN].p.values
    rows.append(dict(outcome=o, n=len(e), brier_qwen_raw=brier_score_loss(y, pe), brier_qwen_cal=brier_score_loss(y, pe_cal),
                     brier_logistic=brier_score_loss(y, p_lg), auc_qwen=roc_auc_score(y, pe),
                     auc_logistic=roc_auc_score(y, p_lg),
                     cal_slope_raw=LogisticRegression(max_iter=2000).fit(logit(pe).reshape(-1, 1), y).coef_[0][0],
                     cal_slope_cal=LogisticRegression(max_iter=2000).fit(logit(np.clip(pe_cal, eps, 1 - eps)).reshape(-1, 1), y).coef_[0][0],
                     cal_intercept_raw=LogisticRegression(max_iter=2000).fit(logit(pe).reshape(-1, 1), y).intercept_[0]))
pd.DataFrame(rows).to_csv("v3_external_calibration_transfer.csv", index=False)
print(pd.DataFrame(rows).round(3).to_string(index=False))
