# workgenesis-medlite

A small check of one step in WorkGenesis (Zhu et al., 2026, arXiv:2609.39325):
grading agent deliverables with an LLM judge.

WorkGenesis grades every rubric item with an LLM, including items that code could
check exactly. I wanted to see how an LLM judge compares to exact code checks on
medical imaging tasks, where many rubric items are computable.

## Setup
- 5 ACDC patients (end-diastole ground-truth masks), each in 4 versions:
  clean, ring break (hole in the myocardium), stray component, LV/RV label swap.
  20 tasks total.
- Task: a segmentation QA request. Report LV/RV volumes, flag implausible slices,
  classify the issue, and write a short QA note.
- Rubric: 9 items. 6 code-checkable (C1-C6), 3 LLM-judged (L1-L3).
- Agent: deepseek-flash, given an inspection report of the mask.
- LLM judge: deepseek-v4-pro, given the same materials a WorkGenesis judge sees
  (request, parsed reference file, deliverable, rubric). No answer key.
- Code judge: exact checks against an answer key.

## Result (code-checkable items only)

| Metric | Value |
|---|---|
| Verdicts compared | 120 |
| Agreement | 104 (87%) |
| LLM passed, code failed | 16 |
| LLM failed, code passed | 0 |
| Deliverables with a real error (code) | 12/20 |
| Deliverables the LLM judge flagged | 0/20 |

All disagreements were on C4 (extra slices flagged) and C5 (issue type).
The judge reasoned from the same evidence as the agent and reached the same
wrong conclusions, e.g. accepting "ring_break" for label swaps (a swap also
breaks the ring check) and accepting normal anatomy near the base and apex
as corruption.

## Caveats
- Small: 20 tasks, 5 patients, synthetic corruptions.
- Agent and judge are from the same model family (Gemini was unavailable due
  to rate limits and outages).
- The agent gets a precomputed inspection report rather than calling tools.

## Running it
1. Download ACDC yourself (not included here) and extract 5 patients to data/raw.
2. `python make_broken.py`, then `python make_tasks.py`
3. Set DEEPSEEK_API_KEY, then run `python agent.py`, `python judge_code.py`,
   `python judge_llm.py`, `python compare.py`
