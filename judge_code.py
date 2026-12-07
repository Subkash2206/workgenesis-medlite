import os, json

TASKS, RUNS = r"tasks", r"runs_v2"
REQ = ["lv_ml", "rv_ml", "flagged_slices", "issue_type", "qa_note"]

def within(a, b, tol=0.05):
    try:
        return abs(float(a) - b) <= tol * b
    except Exception:
        return False

results = {}
for case in sorted(os.listdir(TASKS)):
    key = json.load(open(os.path.join(TASKS, case, "answer_key.json")))
    d = json.load(open(os.path.join(RUNS, case, "deliverable.json")))
    if not d:
        results[case] = {c: False for c in ["C1", "C2", "C3", "C4", "C5", "C6"]}
        continue
    flagged = set(int(z) for z in d.get("flagged_slices", []) if str(z).lstrip("-").isdigit())
    truth = set(key["corrupted_slices"])
    results[case] = {
        "C1": within(d.get("lv_ml"), key["lv_ml"]),
        "C2": within(d.get("rv_ml"), key["rv_ml"]),
        "C3": truth.issubset(flagged),
        "C4": flagged.issubset(truth),
        "C5": d.get("issue_type") == key["issue_type"],
        "C6": all(k in d for k in REQ),
    }
    print(case, results[case])

json.dump(results, open("judge_code.json", "w"), indent=2)