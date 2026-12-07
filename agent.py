import os, json, time
import tools as T

MODEL = "deepseek-flash"
TASKS = r"tasks"
MASKS = r"data\masks"
RUNS = r"runs_v2"


def inspection_report(m, sp):
    """Run all the inspection tools in code and format the results as text."""
    n = m.shape[2]
    lines = [f"Number of slices: {n}"]
    for label in ["LV", "RV", "MYO"]:
        lines.append(f"{label} volume (mL): {T.compute_volume(m, sp, label):.2f}")
    for label in ["LV", "RV", "MYO"]:
        comps = T.components_per_slice(m, label)
        lines.append(f"{label} connected pieces per slice: " +
                     ", ".join(f"{z}:{c}" for z, c in comps.items()))
    enc = []
    for z in range(n):
        e = T.lv_enclosure(m, z)
        if e is not None:
            enc.append(f"{z}:{e:.2f}")
    lines.append("LV boundary fraction touching MYO per slice (1.0 = fully enclosed): " + ", ".join(enc))
    rings = [str(z) for z in range(n) if T.ring_broken(m, z)]
    lines.append("Slices where the MYO ring fails to enclose the LV: " + (", ".join(rings) if rings else "none"))
    return "\n".join(lines)


def already_done(out_dir):
    p = os.path.join(out_dir, "deliverable.json")
    if not os.path.exists(p):
        return False
    try:
        return json.load(open(p)) is not None
    except Exception:
        return False


if __name__ == "__main__":
    from openai import OpenAI
    client = OpenAI(api_key=os.environ["DEEPSEEK_API_KEY"], base_url="https://api.deepseek.com")
    os.makedirs(RUNS, exist_ok=True)

    for case in sorted(os.listdir(TASKS)):
        out_dir = os.path.join(RUNS, case)
        if already_done(out_dir):
            continue
        os.makedirs(out_dir, exist_ok=True)

        m, sp = T.load_mask(os.path.join(MASKS, case + ".nii.gz"))
        prompt = open(os.path.join(TASKS, case, "task.md")).read()
        prompt += "\n\nInspection results for the attached mask:\n" + inspection_report(m, sp)
        prompt += "\n\nBased on these results, return only the JSON object described above."

        try:
            resp = client.chat.completions.create(
                model=MODEL,
                messages=[{"role": "user", "content": prompt}],
                temperature=0.2,
                response_format={"type": "json_object"},
            )
            text = resp.choices[0].message.content or ""
        except Exception as e:
            text = f"ERROR: {e}"

        open(os.path.join(out_dir, "raw.txt"), "w", encoding="utf-8").write(text)
        try:
            d = json.loads(text)
        except Exception:
            d = None
        json.dump(d, open(os.path.join(out_dir, "deliverable.json"), "w"), indent=2)
        print(case, "->", "OK" if d else "NO JSON", d.get("issue_type") if d else "")
        time.sleep(1)