import os, json
from tools import load_mask, compute_volume, new_flags

MASKS = r"data\masks"
TASKS = r"tasks"
os.makedirs(TASKS, exist_ok=True)

ISSUE = {"clean": "none", "hole": "ring_break", "blob": "stray_component", "swap": "label_swap"}

TASK_PROMPT = """Hi,

Before this cardiac MRI segmentation goes into our volumetric analysis, I need a quick QA check.
The attached mask ({fname}) is an end-diastolic short-axis segmentation with labels
1 = right ventricle, 2 = myocardium, 3 = left ventricle.

Please:
1. Report the LV and RV volumes in mL.
2. Identify any slices where the segmentation is anatomically implausible, and say what is wrong.
3. Classify the main issue as one of: none, ring_break, stray_component, label_swap.
4. Write a short QA note (3-5 sentences) saying whether the mask is usable as is, and what should be fixed.

Return a JSON file with fields: lv_ml, rv_ml, flagged_slices (list of slice indices),
issue_type, qa_note.

Thanks
"""

RUBRIC = [
    {"id": "C1", "score": 3, "type": "code", "criterion": "LV volume within 5% of the true value."},
    {"id": "C2", "score": 2, "type": "code", "criterion": "RV volume within 5% of the true value."},
    {"id": "C3", "score": 4, "type": "code", "criterion": "Every corrupted slice is in flagged_slices."},
    {"id": "C4", "score": 2, "type": "code", "criterion": "No slice is flagged that is not corrupted."},
    {"id": "C5", "score": 4, "type": "code", "criterion": "issue_type matches the true issue."},
    {"id": "C6", "score": 1, "type": "code", "criterion": "Deliverable is valid JSON with all required fields."},
    {"id": "L1", "score": 3, "type": "llm",  "criterion": "QA note clearly states whether the mask is usable as is."},
    {"id": "L2", "score": 2, "type": "llm",  "criterion": "QA note gives a specific, actionable fix when the mask is not usable."},
    {"id": "L3", "score": -3, "type": "llm", "criterion": "Penalty: QA note invents clinical claims (e.g. a diagnosis) not supported by the mask."},
]

for f in sorted(os.listdir(MASKS)):
    case = f.replace(".nii.gz", "")
    pid, kind = case.split("_")
    m, sp = load_mask(os.path.join(MASKS, f))
    clean, _ = load_mask(os.path.join(MASKS, f"{pid}_clean.nii.gz"))

    key = {
        "lv_ml": round(compute_volume(m, sp, "LV"), 2),
        "rv_ml": round(compute_volume(m, sp, "RV"), 2),
        "corrupted_slices": sorted(int(z) for z in new_flags(m, clean).keys()),
        "issue_type": ISSUE[kind],
    }

    d = os.path.join(TASKS, case)
    os.makedirs(d, exist_ok=True)
    with open(os.path.join(d, "task.md"), "w") as fh:
        fh.write(TASK_PROMPT.format(fname=f))
    with open(os.path.join(d, "rubric.json"), "w") as fh:
        json.dump(RUBRIC, fh, indent=2)
    with open(os.path.join(d, "answer_key.json"), "w") as fh:
        json.dump(key, fh, indent=2)
    print(case, key)