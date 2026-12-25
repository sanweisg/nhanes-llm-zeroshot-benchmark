import pandas as pd, numpy as np, time, requests, os, re
from sklearn.model_selection import train_test_split

OUT = "llm_v2_qwen_cal.csv"
PORT = 8080
df = pd.read_csv("rep2021/nhanes_analytic_2021_v2.csv")
feats = ["RIDAGEYR","SEX","RIDRETH1","EDU","INDFMPIR","BMXBMI","BMXWAIST","SMOKE_CUR"]
outcomes = {"HTN": "hypertension", "DIAB": "diabetes", "DEPR": "depression"}
RACE = {1: "Mexican American", 2: "Other Hispanic", 3: "Non-Hispanic White", 4: "Non-Hispanic Black", 5: "Other"}
EDU = {1: "less than 9th grade", 2: "9-11th grade", 3: "high school graduate", 4: "some college", 5: "college graduate or above"}

def profile(r):
    return (f"Age: {int(r.RIDAGEYR)}\nSex: {'Male' if r.SEX==0 else 'Female'}\nRace/ethnicity: {RACE.get(int(r.RIDRETH1),'Other')}\n"
            f"Education: {EDU.get(int(r.EDU),'Unknown')}\nIncome-to-poverty ratio: {r.INDFMPIR:.2f}\nBMI: {r.BMXBMI:.1f}\n"
            f"Waist circumference: {r.BMXWAIST:.1f} cm\nCurrent smoker: {'Yes' if r.SMOKE_CUR==1 else 'No'}")

def parse(txt):
    t = str(txt).replace("*", "").replace("`", "").strip().lower()
    t = re.sub(r"^[^a-z]+", "", t)
    if t.startswith("yes"): return 1
    if t.startswith("no"): return 0
    m = re.search(r"\b(yes|no)\b", t)
    return 1 if (m and m.group(1) == "yes") else 0

def p_yes_from_logprobs(lp):
    if not lp: return np.nan
    py = pn = 0.0
    for t in lp:
        tok = t["token"].strip().lower(); pr = np.exp(t["logprob"])
        if tok == "yes": py += pr
        elif tok == "no": pn += pr
    return py / (py + pn) if py + pn > 0 else np.nan

done = set()
if os.path.exists(OUT):
    old = pd.read_csv(OUT); done = set(zip(old.outcome, old.idx))
s = requests.Session(); s.trust_env = False
t0 = time.time(); n = 0
for outcome in ["HTN", "DIAB", "DEPR"]:
    test = pd.read_csv(f"test300_v2_{outcome}.csv")
    d = df.dropna(subset=feats + [outcome, "WTMEC2YR"]).reset_index(drop=True)
    tr = d[~d.SEQN.isin(test.SEQN)].reset_index(drop=True)
    rng = np.random.default_rng(43)
    pos = tr.index[tr[outcome] == 1].to_numpy(); neg = tr.index[tr[outcome] == 0].to_numpy()
    npos = int(round(300 * len(pos) / len(tr)))
    sel = np.sort(np.concatenate([rng.choice(pos, npos, replace=False), rng.choice(neg, 300 - npos, replace=False)]))
    for i in sel:
        if (outcome, int(i)) in done: continue
        r = tr.iloc[int(i)]
        content = (f"You are a health survey assistant. Based on the respondent profile below, predict whether this person has {outcomes[outcome]}. "
                   f"Reply with exactly one word: Yes or No.\n{profile(r)}\nAnswer:")
        body = {"model": "local", "messages": [{"role": "user", "content": content}], "temperature": 0,
                "max_tokens": 4, "logprobs": True, "top_logprobs": 10, "chat_template_kwargs": {"enable_thinking": False}}
        try:
            rr = s.post(f"http://127.0.0.1:{PORT}/v1/chat/completions", json=body, timeout=300)
            j = rr.json(); m = j["choices"][0]
            txt = m["message"].get("content") or ""
            lp = m.get("logprobs", {}).get("content", [None])[0] if m.get("logprobs") else None
            py = p_yes_from_logprobs(lp.get("top_logprobs") if lp else None)
            fr = m.get("finish_reason", "")
        except Exception as e:
            txt = "ERROR:" + str(e)[:80]; py = np.nan; fr = "error"
        pd.DataFrame([{"model": "qwen4-35b", "outcome": outcome, "prompt": "basic", "idx": int(i),
                       "true": int(r[outcome]), "pred": parse(txt), "raw": txt, "p_yes": py, "finish_reason": fr}]).to_csv(
            OUT, mode="a", header=not os.path.exists(OUT), index=False)
        n += 1
        if n % 100 == 0: print("cal calls", n, "elapsed %.0fs" % (time.time() - t0), flush=True)
print("finished qwen calibration, new calls", n, "elapsed %.0fs" % (time.time() - t0), flush=True)
