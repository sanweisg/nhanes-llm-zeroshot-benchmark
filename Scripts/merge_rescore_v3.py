# -*- coding: utf-8 -*-
"""Final install of answer-token scores.
- basic / criteria prompts: every re-run reproduced the recorded answer -> replace p_yes only.
- few-shot prompt: 68 of 520 re-runs gave the opposite answer; for those rows both pred and p_yes
  come from the same (re-run) response so score and answer stay consistent.
"""
import numpy as np, pandas as pd, re


def parse(t):
    t = str(t).replace("*", "").replace("`", "").strip().lower()
    t = re.sub(r"^[^a-z]+", "", t)
    if t.startswith("yes"):
        return 1
    if t.startswith("no"):
        return 0
    m = re.search(r"\b(yes|no)\b", t)
    return 1 if (m and m.group(1) == "yes") else 0


d = pd.read_csv("llm_v2_qwen4.csv")
r = pd.read_csv("llm_v2_qwen4_rescore.csv")
r["pold"] = r.raw_old.map(parse)
r["pnew"] = r.raw_new.map(parse)
m = r.set_index(["outcome", "prompt", "idx"])
k = list(zip(d.outcome, d.prompt, d.idx))
py = m.reindex(k)["p_yes_new"].values
pnew = m.reindex(k)["pnew"].values
d["p_yes_source"] = "first_token"
upd = ~np.isnan(py)
d.loc[upd, "p_yes"] = py[upd]
d.loc[upd, "p_yes_source"] = "answer_token"
# few-shot rows whose re-run answer differed: use re-run answer too
flip = upd & (d.prompt.values == "fewshot") & (d.pred.values != pnew)
print("few-shot flips applied", int(flip.sum()))
d.loc[flip, "pred"] = pnew[flip].astype(int)
d.to_csv("llm_v2_qwen4.csv", index=False)

# other files: all reproduced, replace p_yes only
for fn, keys in [("llm_v2_qwen_cal.csv", ["outcome", "idx"]),
                 ("llm_external_2017_qwen4.csv", ["outcome", "idx"]),
                 ("llm_fullsample_qwen4.csv", ["outcome", "SEQN"]),
                 ("llm_v2_hba1c_qwen.csv", ["outcome", "idx"]),
                 ("llm_v2_fewshot_stability.csv", ["outcome", "exampleset", "idx"])]:
    x = pd.read_csv(fn)
    rr = pd.read_csv(fn.replace(".csv", "_rescore.csv"))
    mm = rr.set_index(keys)["p_yes_new"]
    kk = list(map(tuple, x[keys].values.tolist()))
    v = mm.reindex(kk).values
    x["p_yes_source"] = "first_token"
    u = ~np.isnan(v)
    x.loc[u, "p_yes"] = v[u]
    x.loc[u, "p_yes_source"] = "answer_token"
    x.to_csv(fn, index=False)
    print(fn, "updated", int(u.sum()), "of", len(x))
print("done")
