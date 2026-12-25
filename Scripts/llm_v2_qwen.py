import pandas as pd, numpy as np, time, requests, os, re, sys

OUT = "llm_v2_qwen4.csv"
PORT = 8080
df = pd.read_csv("rep2021/nhanes_analytic_2021_v2.csv")
feats = ["RIDAGEYR","SEX","RIDRETH1","EDU","INDFMPIR","BMXBMI","BMXWAIST","SMOKE_CUR"]
outcomes = {"HTN": "hypertension", "DIAB": "diabetes", "DEPR": "depression"}
DEF = {
 "HTN": "a mean systolic blood pressure of 130 mmHg or higher, or a mean diastolic blood pressure of 80 mmHg or higher, or current use of antihypertensive medication",
 "DIAB": "HbA1c of 6.5% or higher, or a self-reported diagnosis of diabetes",
 "DEPR": "a Patient Health Questionnaire-9 (PHQ-9) score of 10 or higher",
}
RACE = {1: "Mexican American", 2: "Other Hispanic", 3: "Non-Hispanic White", 4: "Non-Hispanic Black", 5: "Other"}
EDU = {1: "less than 9th grade", 2: "9-11th grade", 3: "high school graduate", 4: "some college", 5: "college graduate or above"}

def profile(r):
    return (f"Age: {int(r.RIDAGEYR)}\nSex: {'Male' if r.SEX==0 else 'Female'}\nRace/ethnicity: {RACE.get(int(r.RIDRETH1),'Other')}\n"
            f"Education: {EDU.get(int(r.EDU),'Unknown')}\nIncome-to-poverty ratio: {r.INDFMPIR:.2f}\nBMI: {r.BMXBMI:.1f}\n"
            f"Waist circumference: {r.BMXWAIST:.1f} cm\nCurrent smoker: {'Yes' if r.SMOKE_CUR==1 else 'No'}")

def build_prompt(r, outcome, variant, examples):
    cond = outcomes[outcome]
    if variant == "basic":
        return (f"You are a health survey assistant. Based on the respondent profile below, predict whether this person has {cond}. "
                f"Reply with exactly one word: Yes or No.\n{profile(r)}\nAnswer:")
    if variant == "criteria":
        return (f"You are a health survey assistant. Based on the respondent profile below, predict whether this person has {cond}. "
                f"Use the following definition: {DEF[outcome]}. Reply with exactly one word: Yes or No.\n{profile(r)}\nAnswer:")
    if variant == "fewshot":
        ex = ""
        for er, ey in examples:
            ex += f"Profile:\n{profile(er)}\nAnswer: {'Yes' if ey==1 else 'No'}\n\n"
        return (f"You are a health survey assistant. Based on the respondent profile, predict whether this person has {cond}. "
                f"Reply with exactly one word: Yes or No.\n\nExamples:\n{ex}Now predict for this respondent:\n{profile(r)}\nAnswer:")
    raise ValueError(variant)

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
        tok = t["token"].strip().lower()
        pr = np.exp(t["logprob"])
        if tok == "yes": py += pr
        elif tok == "no": pn += pr
    if py + pn == 0: return np.nan
    return py / (py + pn)

done = set()
if os.path.exists(OUT):
    old = pd.read_csv(OUT); done = set(zip(old.outcome, old.prompt, old.idx))
s = requests.Session(); s.trust_env = False
t0 = time.time(); n = 0
for outcome in ["HTN", "DIAB", "DEPR"]:
    test = pd.read_csv(f"test300_v2_{outcome}.csv").reset_index(drop=True)
    tr_all = df.dropna(subset=feats + [outcome, "WTMEC2YR"]).reset_index(drop=True)
    tr_all = tr_all[~tr_all.SEQN.isin(test.SEQN)].reset_index(drop=True)
    for variant in ["basic", "criteria", "fewshot"]:
        rng = np.random.default_rng(42)
        pos = tr_all.index[tr_all[outcome] == 1].to_numpy(); neg = tr_all.index[tr_all[outcome] == 0].to_numpy()
        ex = []
        for lab in [1, 0]:
            pool = pos if lab == 1 else neg
            for i in rng.choice(pool, 2, replace=False):
                ex.append((tr_all.iloc[int(i)], lab))
        for i in range(len(test)):
            if (outcome, variant, i) in done: continue
            r = test.iloc[i]
            content = build_prompt(r, outcome, variant, ex)
            body = {"model": "local", "messages": [{"role": "user", "content": content}], "temperature": 0,
                    "max_tokens": 4, "logprobs": True, "top_logprobs": 10,
                    "chat_template_kwargs": {"enable_thinking": False}}
            try:
                rr = s.post(f"http://127.0.0.1:{PORT}/v1/chat/completions", json=body, timeout=300)
                j = rr.json(); m = j["choices"][0]
                txt = m["message"].get("content") or ""
                lp = m.get("logprobs", {}).get("content", [None])[0] if m.get("logprobs") else None
                py = p_yes_from_logprobs(lp.get("top_logprobs") if lp else None)
                fr = m.get("finish_reason", "")
            except Exception as e:
                txt = "ERROR:" + str(e)[:80]; py = np.nan; fr = "error"
            rec = pd.DataFrame([{"model": "qwen4-35b", "outcome": outcome, "prompt": variant, "idx": i,
                                 "true": int(r[outcome]), "pred": parse(txt), "raw": txt, "p_yes": py, "finish_reason": fr}])
            rec.to_csv(OUT, mode="a", header=not os.path.exists(OUT), index=False)
            n += 1
            if n % 100 == 0: print("calls", n, "elapsed %.0fs" % (time.time() - t0), flush=True)
print("finished qwen v2, new calls", n, "elapsed %.0fs" % (time.time() - t0), flush=True)

