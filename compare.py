import json

code = json.load(open("judge_code.json"))
llm = json.load(open("judge_llm.json"))
ITEMS = ["C1", "C2", "C3", "C4", "C5", "C6"]

total = agree = llm_pass_code_fail = llm_fail_code_pass = 0
per_item = {i: [0, 0] for i in ITEMS}   # [disagreements, total]
wrong_cases = 0

for case in sorted(code):
    case_wrong = False
    for i in ITEMS:
        c = bool(code[case][i])
        l = bool(llm.get(case, {}).get(i, {}).get("satisfied", False))
        total += 1
        per_item[i][1] += 1
        if not c:
            case_wrong = True
        if c == l:
            agree += 1
        else:
            per_item[i][0] += 1
            if l and not c:
                llm_pass_code_fail += 1
            else:
                llm_fail_code_pass += 1
    wrong_cases += case_wrong

print(f"Code-checkable verdicts compared: {total}")
print(f"Agreement: {agree}/{total} ({agree/total:.0%})")
print(f"LLM passed but code failed: {llm_pass_code_fail}")
print(f"LLM failed but code passed: {llm_fail_code_pass}")
print(f"Deliverables with at least one real error (code): {wrong_cases}/{len(code)}")
llm_flagged = sum(1 for c in llm if any(not v["satisfied"] for v in llm[c].values()))
print(f"Deliverables the LLM judge flagged as having any error: {llm_flagged}/{len(llm)}")
print("\nPer item (disagreements / total):")
for i in ITEMS:
    print(f"  {i}: {per_item[i][0]}/{per_item[i][1]}")