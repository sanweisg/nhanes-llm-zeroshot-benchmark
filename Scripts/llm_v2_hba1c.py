import pandas as pd, numpy as np, time, requests, os, re, sys

MODEL = sys.argv[1] if len(sys.argv) > 1 else "qwen"
PORT = int(sys.argv[2]) if len(sys.argv) > 2 else 8080
OUT = f"llm_v2_hba1c_{MODEL}.csv"
df = pd.read_csv("rep2021/nhanes_analytic_2021_v2.csv")
feats = ["RIDAGEYR","SEX","RIDRETH1","EDU","INDFMPIR","BMXBMI","BMXWAIST","LBXGH","SMOKE_CUR"]
RACE = {1: "Mexican American", 2: "Other Hispanic", 3: "Non-Hispanic White", 4: "Non-Hispanic Black", 5: "Other"}
EDU = {1: "less than 9th grade", 2: "9-11th grade", 3: "high school graduate", 4: "some college", 5: "college graduate or above"}

def profile(r):
    return (f"Age: {int(r.RIDAGEYR)}\nSex: {'Male' if r.SEX==0 else 'Female'}\nRace/ethnicity: {RACE.get(int(r.RIDRETH1),'Other')}\n"
            f"Education: {EDU.get(int(r.EDU),'Unknown')}\nIncome-to-poverty ratio: {r.INDFMPIR:.2f}\nBMI: {r.BMXBMI:.1f}\n"
            f"Waist circumference: {r.BMXWAIST:.1f} cm\nHbA1c: {r.LBXGH:.2f}%\nCurrent smoker: {'Yes' if r.SMOKE_CUR==1 else 'No'}")

def parse(txt):
    t = str(txt).replace("*", "").replace("`", "").strip().lower()
    t = re.sub(r"^[^a-z]+", "", t)
    if t.startswith("yes"): return 1
    if t.startswith("no"): return 0
    m = re.findall(r"\b(yes|no)\b", t)
    return 1 if (m and m[-1] == "yes") else 0

def p_yes(lp):
    if not lp: return np.nan
    best = None
    for t in lp:
        if t["token"].strip().lower() in ("yes", "no"): best = t
    if best is None: return np.nan
    py = pn = 0.0
    for t in best.get("top_logprobs", []):
        tok = t["token"].strip().lower(); pr = np.exp(t["logprob"])
        if tok == "yes": py += pr
        elif tok == "no": pn += pr
    return py / (py + pn) if py + pn > 0 else np.nan

done = set()
if os.path.exists(OUT):
    old = pd.read_csv(OUT); done = set(old.idx)
s = requests.Session(); s.trust_env = False
test = pd.read_csv("test300_v2_DIAB.csv")
test = test[test.LBXGH.notna()].reset_index(drop=True)
t0 = time.time(); n = 0
for i in range(len(test)):
    if i in done: continue
    r = test.iloc[i]
    content = ("You are a health survey assistant. Based on the respondent profile below, predict whether this person has diabetes. "
               "Reply with exactly one word: Yes or No.\n" + profile(r) + "\nAnswer:")
    body = {"model": "local", "messages": [{"role": "user", "content": content}], "temperature": 0,
            "max_tokens": 4 if MODEL == "qwen" else 600, "logprobs": True, "top_logprobs": 10,
            "chat_template_kwargs": {"enable_thinking": False} if MODEL == "qwen" else {"reasoning_effort": "low"}}
    try:
        rr = s.post(f"http://127.0.0.1:{PORT}/v1/chat/completions", json=body, timeout=400)
        j = rr.json(); m = j["choices"][0]
        txt = m["message"].get("content") or ""
        lp = m.get("logprobs", {}).get("content") if m.get("logprobs") else None
        py = p_yes(lp)
        fr = m.get("finish_reason", "")
    except Exception as e:
        txt = ""; py = np.nan; fr = "error"
    pd.DataFrame([{"model": MODEL, "outcome": "DIAB", "prompt": "basic+hba1c", "idx": i, "true": int(r["DIAB"]),
                   "pred": parse(txt), "raw": txt, "p_yes": py, "finish_reason": fr}]).to_csv(
        OUT, mode="a", header=not os.path.exists(OUT), index=False)
    n += 1
    if n % 50 == 0: print("calls", n, "elapsed %.0fs" % (time.time() - t0), flush=True)
print("finished hba1c", MODEL, "new calls", n, "elapsed %.0fs" % (time.time() - t0), flush=True)
