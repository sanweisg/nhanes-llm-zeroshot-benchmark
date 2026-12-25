import pandas as pd, numpy as np
from sklearn.metrics import accuracy_score, balanced_accuracy_score, roc_auc_score, brier_score_loss, matthews_corrcoef
from sklearn.linear_model import LogisticRegression

q = pd.read_csv("llm_v2_qwen4.csv")
m = pd.read_csv("llm_v2_muse.csv")
trad = pd.read_csv("traditional_baselines_v2.csv")
tp = pd.read_csv("traditional_v2_pred.csv")
cal = pd.read_csv("llm_v2_qwen_cal.csv")
rng = np.random.default_rng(7)

def hard(y, pred):
    tp_ = ((pred == 1) & (y == 1)).sum(); tn = ((pred == 0) & (y == 0)).sum()
    fp = ((pred == 1) & (y == 0)).sum(); fn = ((pred == 0) & (y == 1)).sum()
    sens = tp_/(tp_+fn) if tp_+fn else np.nan; spec = tn/(tn+fp) if tn+fp else np.nan
    ppv = tp_/(tp_+fp) if tp_+fp else np.nan; npv = tn/(tn+fn) if tn+fn else np.nan
    return dict(acc=accuracy_score(y, pred), bacc=balanced_accuracy_score(y, pred), sens=sens, spec=spec,
                ppv=ppv, npv=npv, mcc=matthews_corrcoef(y, pred), yes_rate=pred.mean())

rows = []
for o in ["HTN", "DIAB", "DEPR"]:
    test = pd.read_csv(f"test300_v2_{o}.csv"); y = test[o].values.astype(int); w = test.WTMEC2YR.values
    for pr in ["basic", "criteria", "fewshot"]:
        s = q[(q.outcome == o) & (q.prompt == pr)].sort_values("idx")
        assert len(s) == 300
        rows.append(dict(outcome=o, model=f"Qwen4-35B ({pr})", **hard(y, s.pred.values),
                         auc=roc_auc_score(y, s.p_yes.values), auc_w=roc_auc_score(y, s.p_yes.values, sample_weight=w),
                         brier=brier_score_loss(y, s.p_yes.values)))
    s = m[m.outcome == o].sort_values("idx"); assert len(s) == 300
    rows.append(dict(outcome=o, model="Muse-30B (reasoning)", **hard(y, s.pred.values),
                     auc=roc_auc_score(y, s.p_yes.values), auc_w=roc_auc_score(y, s.p_yes.values, sample_weight=w),
                     brier=brier_score_loss(y, s.p_yes.values)))
    for _, r in trad[trad.outcome == o].iterrows():
        rows.append(dict(outcome=o, model=r.model, acc=r.acc, bacc=r.bacc, sens=r.sens, spec=r.spec, ppv=r.ppv,
                         npv=r.npv, mcc=r.mcc, yes_rate=r.yes_rate, auc=r.auc, auc_w=r.auc_w, brier=r.brier))
res = pd.DataFrame(rows); res.to_csv("v2_main_summary.csv", index=False)
pd.set_option("display.width", 320)
print(res.round(3).to_string(index=False))

def boot_ci(y, p, B=2000):
    out = []
    for _ in range(B):
        i = rng.integers(0, len(y), len(y))
        if len(set(y[i])) < 2: continue
        out.append(roc_auc_score(y[i], p[i]))
    return np.percentile(out, [2.5, 97.5])

def boot_diff(y, pa, pb, B=2000):
    out = []
    for _ in range(B):
        i = rng.integers(0, len(y), len(y))
        if len(set(y[i])) < 2: continue
        out.append(roc_auc_score(y[i], pa[i]) - roc_auc_score(y[i], pb[i]))
    return np.percentile(out, [2.5, 97.5])

ci = []
for o in ["HTN", "DIAB", "DEPR"]:
    test = pd.read_csv(f"test300_v2_{o}.csv"); y = test[o].values.astype(int)
    pq = q[(q.outcome == o) & (q.prompt == "basic")].sort_values("idx").p_yes.values
    pm = m[m.outcome == o].sort_values("idx").p_yes.values
    pl = tp[(tp.outcome == o) & (tp.model == "Logistic")].set_index("SEQN").loc[test.SEQN].p.values
    aq, am, al = roc_auc_score(y, pq), roc_auc_score(y, pm), roc_auc_score(y, pl)
    lo, hi = boot_ci(y, pm); loq, hiq = boot_ci(y, pq); lol, hil = boot_ci(y, pl)
    dqm = boot_diff(y, pq, pm); dlm = boot_diff(y, pl, pm); dlq = boot_diff(y, pl, pq)
    ci.append(dict(outcome=o, logistic=round(al,3), logistic_lo=round(lol,3), logistic_hi=round(hil,3),
                   qwen=round(aq,3), qwen_lo=round(loq,3), qwen_hi=round(hiq,3),
                   muse=round(am,3), muse_lo=round(lo,3), muse_hi=round(hi,3),
                   log_minus_qwen=round(al-aq,3), lq_lo=round(dlq[0],3), lq_hi=round(dlq[1],3),
                   log_minus_muse=round(al-am,3), lm_lo=round(dlm[0],3), lm_hi=round(dlm[1],3),
                   qwen_minus_muse=round(aq-am,3), qm_lo=round(dqm[0],3), qm_hi=round(dqm[1],3)))
ci = pd.DataFrame(ci); ci.to_csv("v2_auc_ci.csv", index=False)
print("\n", ci.to_string(index=False))

# independent calibration (Platt on training calibration sample -> test)
calrows = []
for o in ["HTN", "DIAB", "DEPR"]:
    test = pd.read_csv(f"test300_v2_{o}.csv"); y = test[o].values.astype(int)
    c = cal[cal.outcome == o]; t = q[(q.outcome == o) & (q.prompt == "basic")].sort_values("idx")
    lr = LogisticRegression().fit(c.p_yes.values.reshape(-1,1), c["true"].values)
    p = t.p_yes.values; pc = lr.predict_proba(p.reshape(-1,1))[:,1]
    calrows.append(dict(outcome=o, raw_brier=round(brier_score_loss(y, p),3), platt_brier=round(brier_score_loss(y, pc),3),
                        raw_auc=round(roc_auc_score(y, p),3), platt_auc=round(roc_auc_score(y, pc),3),
                        mean_p_raw=round(p.mean(),3), mean_p_platt=round(pc.mean(),3), true=round(y.mean(),3)))
print("\n", pd.DataFrame(calrows).to_string(index=False))
pd.DataFrame(calrows).to_csv("v2_calibration.csv", index=False)

# subgroups age/sex for Qwen basic and Muse
sub = []
for o in ["HTN", "DIAB", "DEPR"]:
    test = pd.read_csv(f"test300_v2_{o}.csv").reset_index(drop=True)
    test["qwen"] = q[(q.outcome == o) & (q.prompt == "basic")].sort_values("idx").pred.values
    test["muse"] = m[m.outcome == o].sort_values("idx").pred.values
    test["ageg"] = pd.cut(test.RIDAGEYR, [17, 40, 60, 80])
    for col in ["ageg", "SEX"]:
        for g, gg in test.groupby(col, observed=True):
            y = gg[o].values.astype(int)
            for name in ["qwen", "muse"]:
                p = gg[name].values
                sub.append(dict(outcome=o, group=col, level=str(g), model=name, n=len(gg), true_rate=y.mean(),
                                pred_rate=p.mean(), bacc=balanced_accuracy_score(y, p) if len(set(y)) > 1 else np.nan))
pd.DataFrame(sub).to_csv("v2_subgroups.csv", index=False)
print("\nsubgroups saved", len(sub))
