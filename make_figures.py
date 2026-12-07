import os, json
import numpy as np
import matplotlib.pyplot as plt
from matplotlib.colors import ListedColormap
from tools import load_mask

os.makedirs("figures", exist_ok=True)

# 1) corruption examples: middle slice of patient001
cmap = ListedColormap(["black", "#4C72B0", "#55A868", "#C44E52"])  # bg, RV, MYO, LV
kinds = ["clean", "hole", "blob", "swap"]
titles = ["Clean", "Ring break", "Stray component", "LV/RV label swap"]
fig, axes = plt.subplots(1, 4, figsize=(14, 4))
for ax, k, t in zip(axes, kinds, titles):
    m, _ = load_mask(os.path.join("data", "masks", f"patient001_{k}.nii.gz"))
    z = m.shape[2] // 2
    ax.imshow(np.rot90(m[:, :, z]), cmap=cmap, vmin=0, vmax=3, interpolation="nearest")
    ax.set_title(t)
    ax.axis("off")
fig.suptitle("patient001, middle slice (blue = RV, green = MYO, red = LV)")
plt.tight_layout()
plt.savefig(os.path.join("figures", "corruptions.png"), dpi=150)
plt.close()

# 2) pass rate per code-checkable item: code judge vs LLM judge
code = json.load(open("judge_code.json"))
llm = json.load(open("judge_llm.json"))
items = ["C1", "C2", "C3", "C4", "C5", "C6"]
code_rate = [np.mean([code[c][i] for c in code]) for i in items]
llm_rate = [np.mean([llm[c][i]["satisfied"] for c in llm]) for i in items]

x = np.arange(len(items))
fig, ax = plt.subplots(figsize=(8, 4))
ax.bar(x - 0.2, code_rate, 0.4, label="Code judge")
ax.bar(x + 0.2, llm_rate, 0.4, label="LLM judge")
ax.set_xticks(x)
ax.set_xticklabels(items)
ax.set_ylabel("Pass rate (20 deliverables)")
ax.set_ylim(0, 1.05)
ax.legend()
ax.set_title("Same deliverables, two judges")
plt.tight_layout()
plt.savefig(os.path.join("figures", "judge_comparison.png"), dpi=150)
plt.close()
print("saved figures/corruptions.png and figures/judge_comparison.png")