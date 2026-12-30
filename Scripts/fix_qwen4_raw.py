# -*- coding: utf-8 -*-
"""Make raw and pred consistent in llm_v2_qwen4.csv: keep the first-run answer in raw_original,
put the answer actually used (rerun) in raw, and record which answer was used."""
import pandas as pd

p = "llm_v2_qwen4.csv"
d = pd.read_csv(p)
ans = d["raw"].astype(str).str.extract(r"(Yes|No)")[0]
pred_ans = d["pred"].map({1: "Yes", 0: "No"})
mis = ans != pred_ans
print("rows", len(d), "mismatch", int(mis.sum()))

d["raw_original"] = ""
d["answer_used_from"] = "first_run"
d.loc[mis, "raw_original"] = d.loc[mis, "raw"]
d.loc[mis, "raw"] = pred_ans[mis]
d.loc[mis, "answer_used_from"] = "rerun"

# verify
ans2 = d["raw"].astype(str).str.extract(r"(Yes|No)")[0]
print("mismatch after", int((ans2 != pred_ans).sum()))
d.to_csv(p, index=False)
print(d.loc[mis, ["outcome", "prompt", "idx", "raw_original", "raw", "pred", "p_yes"]].head(5).to_string())
