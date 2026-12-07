# workgenesis-medlite

A small check of one step in WorkGenesis (Zhu et al., 2026, arXiv:2609.39325):
grading agent deliverables with an LLM judge.

WorkGenesis grades every rubric item with an LLM, including items that code could
check exactly. I wanted to see how an LLM judge compares to exact code checks on
medical imaging tasks, where many rubric items are computable.

## Setup

- 5 ACDC patients (end-diastole ground-truth masks), each in 4 versions:
  clean, ring break (hole in the myocardium), stray component, LV/RV label swap.
  20 tasks total. Each corruption is on the middle slice.
- Task: a segmentation QA request. Report LV/RV volumes, flag implausible slices,
  classify the issue, and write a short QA note.
- Rubric: 9 items. 6 code-checkable (C1-C6), 3 LLM-judged (L1-L3).
- Agent: deepseek-flash, given an inspection report of the mask
  (volumes, connected components per slice, LV enclosure by myocardium, ring check).
- LLM judge: deepseek-v4-pro, given the same materials a WorkGenesis judge sees
  (request, parsed reference file, deliverable, rubric). No answer key.
- Code judge: exact checks against an answer key.

![Corruptions](figures/corruptions.png)

## Rubric

| ID | Type | Criterion |
|---|---|---|
| C1 | code | LV volume within 5% of the true value |
| C2 | code | RV volume within 5% of the true value |
| C3 | code | Every corrupted slice is flagged |
| C4 | code | No slice is flagged that is not corrupted |
| C5 | code | issue_type matches the true issue |
| C6 | code | Valid JSON with all required fields |
| L1 | LLM | QA note states whether the mask is usable |
| L2 | LLM | QA note gives a specific fix when needed |
| L3 | LLM | Penalty: QA note invents clinical claims |

## Result

| Metric | Value |
|---|---|
| Code-checkable verdicts compared | 120 |
| Agreement | 104 (87%) |
| LLM passed, code failed | 16 |
| LLM failed, code passed | 0 |
| Deliverables with a real error (code) | 12/20 |
| Deliverables the LLM judge flagged | 0/20 |

![Judge comparison](figures/judge_comparison.png)

All disagreements were on C4 (extra slices flagged) and C5 (issue type).
The volume and format items agreed perfectly.

## Why the judge missed them

The judge reasoned from the same evidence as the agent and reached the same
wrong conclusions. Two patterns:

- **Label swaps read as ring breaks.** After a swap, the "LV" is really the RV,
  which the myocardium does not surround, so the ring check fails too. The agent
  called all 5 swaps `ring_break`, and the judge accepted it. Example rationale:
  > "The main issue is a myocardial ring break at slice 5, so issue_type
  > 'ring_break' is correct."
- **Normal anatomy read as corruption.** In 3 of 5 clean masks, the agent flagged
  normal anatomy near the base or apex (e.g. the RV appearing in two pieces).
  The judge accepted those flags as real corruption.

This is also where it is hardest to say whose fault an error is. The RV case could
be the agent missing anatomy, or the task not saying the RV can look split. In
WorkGenesis terms, that is an Agent vs Task attribution question, and a judge that
sees no more than the agent cannot settle it.

## Caveats

- Small: 20 tasks, 5 patients, synthetic corruptions.
- Agent and judge are from the same model family (Gemini was unavailable due
  to rate limits and outages). The one Gemini verdict obtained showed the same
  pattern.
- The agent gets a precomputed inspection report rather than calling tools.

## Files

| File | What it does |
|---|---|
| `tools.py` | Mask loading, volumes, structural checks |
| `make_broken.py` | Creates the corrupted masks |
| `make_tasks.py` | Writes task prompts, rubrics and answer keys |
| `agent.py` | Runs the agent on every task |
| `judge_code.py` | Exact checks against the answer key |
| `judge_llm.py` | LLM judge on all rubric items |
| `compare.py` | Agreement statistics |
| `make_figures.py` | Figures in this README |

## Running it

1. Download ACDC yourself (not included here) and extract 5 patients to data/raw.
2. `python make_broken.py`, then `python make_tasks.py`
3. Set DEEPSEEK_API_KEY, then run `python agent.py`, `python judge_code.py`,
   `python judge_llm.py`, `python compare.py`, `python make_figures.py`
