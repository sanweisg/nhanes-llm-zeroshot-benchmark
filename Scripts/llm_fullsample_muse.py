import pandas as pd, numpy as np, time, requests, os, re

OUT = "llm_fullsample_muse.csv"
PORT = 8081
df = pd.read_csv("rep2021/nhanes_analytic_2021_v2.csv")
feats = ["RIDAGEYR","SEX","RIDRETH1","EDU","INDFMPIR","BMXBMI","BMXWAIST","SMOKE_CUR"]
outcomes = {"HTN": "hypertension", "DIAB": "diabetes", "DEPR": "depression"}
RACE = {1: "Mexican American", 2: "Other Hispanic", 3: "Non-Hispanic White", 4: "Non-Hispanic Black", 5: "Other"}
EDU = {1: "less than 9th grade", 2: "9-11th grade", 3: "high school graduate", 4: "some college", 5: "college graduate or above"}

def profile(r):
    return (f"Age: {int(r.RIDAGEYR)}\nSex: {'Male' if r.SEX==0 else 'Female'}\nRace/ethnicity: {RACE.get(int(r.RIDRETH1),'Other')}\n"
            f"Education: {EDU.get(int(r.EDU),'Unknown')}\nIncome-to-poverty ratio: {r.INDFMPIR:.2f}\nBMI: {r.BMXBMI:.1f}\n"
            f"Waist circumference: {r.BMXWAIST:.1f} cm\nCurrent smoker: {'Yes' if r.SMOKE_CUR==1 else 'No'}")

def build_prompt(r, outcome):
    return (f"You are a health survey assistant. Based on the respondent profile below, predict whether this person has {outcomes[outcome]}. "
            f"Reply with exactly one word: Yes or No.\n{profile(r)}\nAnswer:")

def parse(txt):
    t = str(txt).replace("*", "").replace("`", "").strip().lower()
    t = re.sub(r"^[^a-z]+", "", t)
    if t.startswith("yes"): return 1
    if t.startswith("no"): return 0
    m = re.findall(r"\b(yes|no)\b", t)
    return 1 if (m and m[-1] == "yes") else 0

def p_yes_from_content(lp):
    if not lp: return np.nan
    best = None
    for t in lp:
        if t["token"].strip().lower() in ("yes", "no"):
            best = t
    if best is None: return np.nan
    py = pn = 0.0
    for t in best.get("top_logprobs", []):
        tok = t["token"].strip().lower()
        pr = np.exp(t["logprob"])
        if tok == "yes": py += pr
        elif tok == "no": pn += pr
    if py + pn == 0: return np.nan
    return py / (py + pn)

done = set()
if os.path.exists(OUT):
    old = pd.read_csv(OUT); done = set(zip(old.outcome, old.SEQN))
s = requests.Session(); s.trust_env = False
t0 = time.time(); n = 0
for outcome in ["HTN", "DIAB", "DEPR"]:
    d = df.dropna(subset=feats + [outcome, "WTMEC2YR"]).reset_index(drop=True)
    for i in range(len(d)):
        r = d.iloc[i]
        if (outcome, int(r.SEQN)) in done: continue
        content = build_prompt(r, outcome)
        txt = ""; py = np.nan; fr = ""; mt_used = 600
        for mt in (600, 900):
            body = {"model": "local", "messages": [{"role": "user", "content": content}], "temperature": 0,
                    "max_tokens": mt, "logprobs": True, "top_logprobs": 20,
                    "chat_template_kwargs": {"reasoning_effort": "low"}}
            try:
                rr = s.post(f"http://127.0.0.1:{PORT}/v1/chat/completions", json=body, timeout=900)
                j = rr.json(); m = j["choices"][0]
                txt = m["message"].get("content") or ""
                fr = m.get("finish_reason", "")
                lp = m.get("logprobs", {}).get("content") if m.get("logprobs") else None
                py = p_yes_from_content(lp)
            except Exception as e:
                txt = "ERROR:" + str(e)[:80]; fr = "error"; py = np.nan
            mt_used = mt
            if fr == "length" and mt == 600:
                continue
            break
        pd.DataFrame([{"model": "muse-30b-reasoning-low", "outcome": outcome, "prompt": "basic", "idx": i, "SEQN": int(r.SEQN),
                       "true": int(r[outcome]), "pred": parse(txt), "raw": txt, "p_yes": py,
                       "finish_reason": fr, "max_tokens": mt_used, "p_yes_source": "answer_token"}]).to_csv(
            OUT, mode="a", header=not os.path.exists(OUT), index=False)
        n += 1
        if n % 50 == 0:
            el = time.time() - t0
            print("calls", n, "elapsed %.0fs" % el, "%.1fs/call" % (el / n), flush=True)
print("finished fullsample muse, new calls", n, "elapsed %.0fs" % (time.time() - t0), flush=True)
