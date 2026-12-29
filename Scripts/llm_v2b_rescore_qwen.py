# -*- coding: utf-8 -*-
"""Re-score the Qwen4 answers that began with Markdown ('**Yes**'): re-send the identical prompt,
then read the token probability at the token where the model actually emits Yes/No."""
import os, re, sys, time
import numpy as np, pandas as pd, requests

PORT = 8080
df = pd.read_csv("rep2021/nhanes_analytic_2021_v2.csv")
feats = ["RIDAGEYR", "SEX", "RIDRETH1", "EDU", "INDFMPIR", "BMXBMI", "BMXWAIST", "SMOKE_CUR"]
outcomes = {"HTN": "hypertension", "DIAB": "diabetes", "DEPR": "depression"}
RACE = {1: "Mexican American", 2: "Other Hispanic", 3: "Non-Hispanic White", 4: "Non-Hispanic Black", 5: "Other"}
EDU = {1: "less than 9th grade", 2: "9-11th grade", 3: "high school graduate", 4: "some college", 5: "college graduate or above"}
DEF = {"HTN": "a mean systolic blood pressure of 130 mmHg or higher, or a mean diastolic blood pressure of 80 mmHg or higher, or current use of antihypertensive medication",
       "DIAB": "HbA1c of 6.5% or higher, or a self-reported diagnosis of diabetes",
       "DEPR": "a Patient Health Questionnaire-9 (PHQ-9) score of 10 or higher"}


def profile(r, hba1c=False):
    s = (f"Age: {int(r.RIDAGEYR)}\nSex: {'Male' if r.SEX == 0 else 'Female'}\nRace/ethnicity: {RACE.get(int(r.RIDRETH1), 'Other')}\n"
         f"Education: {EDU.get(int(r.EDU), 'Unknown')}\nIncome-to-poverty ratio: {r.INDFMPIR:.2f}\nBMI: {r.BMXBMI:.1f}\n"
         f"Waist circumference: {r.BMXWAIST:.1f} cm\n")
    if hba1c:
        s += f"HbA1c: {r.LBXGH:.2f}%\n"
    s += f"Current smoker: {'Yes' if r.SMOKE_CUR == 1 else 'No'}"
    return s


def prompt_basic(r, outcome, hba1c=False):
    return (f"You are a health survey assistant. Based on the respondent profile below, predict whether this person has {outcomes[outcome]}. "
            f"Reply with exactly one word: Yes or No.\n{profile(r, hba1c)}\nAnswer:")


def prompt_criteria(r, outcome):
    return (f"You are a health survey assistant. Based on the respondent profile below, predict whether this person has {outcomes[outcome]}. "
            f"Use the following definition: {DEF[outcome]}. Reply with exactly one word: Yes or No.\n{profile(r)}\nAnswer:")


def prompt_fewshot(r, outcome, examples):
    ex = ""
    for er, ey in examples:
        ex += f"Profile:\n{profile(er)}\nAnswer: {'Yes' if ey == 1 else 'No'}\n\n"
    return (f"You are a health survey assistant. Based on the respondent profile below, predict whether this person has {outcomes[outcome]}. "
            f"Reply with exactly one word: Yes or No.\n\nExamples:\n{ex}Now predict for this respondent:\n{profile(r)}\nAnswer:")


def prompt_fewshot_stab(r, outcome, examples):
    ex = ""
    for er, ey in examples:
        ex += f"Profile:\n{profile(er)}\nAnswer: {'Yes' if ey == 1 else 'No'}\n\n"
    return (f"You are a health survey assistant. Based on the respondent profile, predict whether this person has {outcomes[outcome]}. "
            f"Reply with exactly one word: Yes or No.\n\nExamples:\n{ex}Now predict for this respondent:\n{profile(r)}\nAnswer:")


def examples_for(outcome, seed):
    test = pd.read_csv(f"test300_v2_{outcome}.csv").reset_index(drop=True)
    tr = df.dropna(subset=feats + [outcome, "WTMEC2YR"]).reset_index(drop=True)
    tr = tr[~tr.SEQN.isin(test.SEQN)].reset_index(drop=True)
    rng = np.random.default_rng(seed)
    pos = tr.index[tr[outcome] == 1].to_numpy(); neg = tr.index[tr[outcome] == 0].to_numpy()
    ex = []
    for lab in [1, 0]:
        pool = pos if lab == 1 else neg
        for i in rng.choice(pool, 2, replace=False):
            ex.append((tr.iloc[int(i)], lab))
    return ex


s = requests.Session(); s.trust_env = False


def call(content):
    body = {"model": "local", "messages": [{"role": "user", "content": content}], "temperature": 0,
            "max_tokens": 4, "logprobs": True, "top_logprobs": 10,
            "chat_template_kwargs": {"enable_thinking": False}}
    for attempt in range(3):
        try:
            j = s.post(f"http://127.0.0.1:{PORT}/v1/chat/completions", json=body, timeout=300).json()
            m = j["choices"][0]
            txt = m["message"].get("content") or ""
            lp = m.get("logprobs", {}).get("content", []) if m.get("logprobs") else []
            return txt, lp
        except Exception as e:
            if attempt == 2:
                return "ERROR:" + str(e)[:80], []
            time.sleep(2)


def p_yes_at_answer(lp):
    """probability of Yes vs No at the content token that is the Yes/No answer"""
    if not lp:
        return np.nan, None
    pos = None
    for i, t in enumerate(lp):
        if t["token"].strip().lower() in ("yes", "no"):
            pos = i
            break
    if pos is None:
        return np.nan, None
    py = pn = 0.0
    for t in lp[pos].get("top_logprobs", []):
        tok = t["token"].strip().lower(); pr = np.exp(t["logprob"])
        if tok == "yes":
            py += pr
        elif tok == "no":
            pn += pr
    return (py / (py + pn) if py + pn > 0 else np.nan), pos


# ---------------- file-specific prompt builders ----------------
def run_file(fn, key_cols, prompt_of):
    d = pd.read_csv(fn)
    mask = d.raw.astype(str).str.contains(r"\*")
    idxs = d.index[mask].tolist()
    out_fn = fn.replace(".csv", "_rescore.csv")
    done = set()
    if os.path.exists(out_fn):
        done = set(map(tuple, pd.read_csv(out_fn)[key_cols].values.tolist()))
    t0 = time.time(); n = 0
    for i in idxs:
        row = d.loc[i]
        key = tuple(row[c] for c in key_cols)
        if key in done:
            continue
        content = prompt_of(row)
        txt, lp = call(content)
        py, pos = p_yes_at_answer(lp)
        rec = {c: row[c] for c in key_cols}
        rec.update(raw_old=row.raw, raw_new=txt, same=(str(txt).strip() == str(row.raw).strip()),
                   p_yes_old=row.p_yes, p_yes_new=py, ans_pos=pos)
        pd.DataFrame([rec]).to_csv(out_fn, mode="a", header=not os.path.exists(out_fn), index=False)
        n += 1
        if n % 100 == 0:
            print(fn, n, "elapsed %.0fs" % (time.time() - t0), flush=True)
    print("done", fn, n, flush=True)


# 1. test sets
t = pd.read_csv("test300_v2_HTN.csv")


def p_test(row):
    test = pd.read_csv(f"test300_v2_{row.outcome}.csv").reset_index(drop=True)
    r = test.iloc[int(row.idx)]
    if row.prompt == "basic":
        return prompt_basic(r, row.outcome)
    if row.prompt == "criteria":
        return prompt_criteria(r, row.outcome)
    return prompt_fewshot(r, row.outcome, examples_for(row.outcome, 42))


run_file("llm_v2_qwen4.csv", ["outcome", "prompt", "idx"], p_test)


# 2. calibration sample
def p_cal(row):
    test = pd.read_csv(f"test300_v2_{row.outcome}.csv")
    d = df.dropna(subset=feats + [row.outcome, "WTMEC2YR"]).reset_index(drop=True)
    tr = d[~d.SEQN.isin(test.SEQN)].reset_index(drop=True)
    r = tr.iloc[int(row.idx)]
    return prompt_basic(r, row.outcome)


run_file("llm_v2_qwen_cal.csv", ["outcome", "idx"], p_cal)


# 3. external 2017-2018
def p_ext(row):
    test = pd.read_csv(f"test300_2017_{row.outcome}.csv").reset_index(drop=True)
    return prompt_basic(test.iloc[int(row.idx)], row.outcome)


run_file("llm_external_2017_qwen4.csv", ["outcome", "idx"], p_ext)


# 4. full sample
def p_full(row):
    d = df.dropna(subset=feats + [row.outcome, "WTMEC2YR"]).reset_index(drop=True)
    r = d[d.SEQN == row.SEQN].iloc[0]
    return prompt_basic(r, row.outcome)


run_file("llm_fullsample_qwen4.csv", ["outcome", "SEQN"], p_full)


# 5. HbA1c sensitivity
def p_hb(row):
    test = pd.read_csv("test300_v2_DIAB.csv")
    test = test[test.LBXGH.notna()].reset_index(drop=True)
    return prompt_basic(test.iloc[int(row.idx)], "DIAB", hba1c=True)


run_file("llm_v2_hba1c_qwen.csv", ["outcome", "idx"], p_hb)


# 6. few-shot stability
def p_stab(row):
    test = pd.read_csv(f"test300_v2_{row.outcome}.csv").reset_index(drop=True)
    seed = 101 if row.exampleset == "s101" else 202
    return prompt_fewshot_stab(test.iloc[int(row.idx)], row.outcome, examples_for(row.outcome, seed))


run_file("llm_v2_fewshot_stability.csv", ["outcome", "exampleset", "idx"], p_stab)
print("ALL RESCORE DONE", flush=True)
