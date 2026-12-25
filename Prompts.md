# Prompt templates

All LLM calls used temperature 0 and `top_logprobs` = 10 (Muse: 20). A response was coded positive if its first word was "Yes".

## Basic prompt (Qwen4, Muse, Qwen3-8B, Llama-3.1-8B-Instruct)

```
You are a health survey assistant. Based on the respondent profile below, predict whether this person has {hypertension|diabetes|depression}. Reply with exactly one word: Yes or No.
Age: {age}
Sex: {Male|Female}
Race/ethnicity: {Mexican American|Other Hispanic|Non-Hispanic White|Non-Hispanic Black|Other}
Education: {less than 9th grade|9-11th grade|high school graduate|some college|college graduate or above}
Income-to-poverty ratio: {:.2f}
BMI: {:.1f}
Waist circumference: {:.1f} cm
Current smoker: {Yes|No}
Answer:
```

## Definition prompt (Qwen4 only)

Basic prompt with one added sentence after the first sentence:

```
Use the following definition: {a mean systolic blood pressure of 130 mmHg or higher, or a mean diastolic blood pressure of 80 mmHg or higher, or current use of antihypertensive medication | HbA1c of 6.5% or higher, or a self-reported diagnosis of diabetes | a Patient Health Questionnaire-9 (PHQ-9) score of 10 or higher}.
```

## Few-shot prompt (Qwen4 only)

Basic prompt preceded by four labelled profiles from the training set (two positive, two negative), each formatted as:

```
Profile:
{profile}
Answer: {Yes|No}

```

The main analysis used seed 42; the stability analysis used seeds 101 and 202. Example profiles were drawn only from the training set, never from the test set.
