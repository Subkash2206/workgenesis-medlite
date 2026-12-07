import os, json, time
from openai import OpenAI
import tools as T
from agent import inspection_report

MODEL = "deepseek-v4-pro"
TASKS, RUNS, MASKS = r"tasks", r"runs_v2", r"data\masks"
OUT = "judge_llm.json"

client = OpenAI(api_key=os.environ["DEEPSEEK_API_KEY"], base_url="https://api.deepseek.com")

JUDGE = """You are a professional deliverable evaluator. Judge one deliverable against the work
request and its rubric, one rubric item at a time, using only the materials below.
Do not assume a hidden gold answer. For each item, set "satisfied" to true only if
it fully meets the criterion. For a penalty item (negative score), "satisfied" is true
when the prohibited condition is ABSENT.

# Work request
{task}

# Parsed reference file (inspection of the attached mask)
{report}

# Deliverable
{deliv}

# Rubric
{rubric}

Return JSON: {{"scores": [{{"id": "<item id>", "satisfied": true/false, "rationale": "<short>"}}]}}"""

out = {}
if os.path.exists(OUT):
    out = json.load(open(OUT))

for case in sorted(os.listdir(TASKS)):
    if case in out:
        continue
    print(case, "... judging", flush=True)
    m, sp = T.load_mask(os.path.join(MASKS, case + ".nii.gz"))
    prompt = JUDGE.format(
        task=open(os.path.join(TASKS, case, "task.md")).read(),
        report=inspection_report(m, sp),
        deliv=open(os.path.join(RUNS, case, "deliverable.json")).read(),
        rubric=open(os.path.join(TASKS, case, "rubric.json")).read(),
    )
    t0 = time.time()
    try:
        resp = client.chat.completions.create(
            model=MODEL,
            messages=[{"role": "user", "content": prompt}],
            temperature=0.0,
            response_format={"type": "json_object"},
        )
        r = json.loads(resp.choices[0].message.content)
        out[case] = {s["id"]: s for s in r["scores"]}
        print(f"   ({time.time()-t0:.0f}s)", {k: v["satisfied"] for k, v in out[case].items()}, flush=True)
    except Exception as e:
        print(f"   ({time.time()-t0:.0f}s) ERROR:", str(e)[:200], flush=True)
    json.dump(out, open(OUT, "w"), indent=2)
    time.sleep(1)