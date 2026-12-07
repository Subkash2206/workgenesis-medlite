import os
from tools import load_mask, compute_volume, flag_slices

MASKS = r"data\masks"
for f in sorted(os.listdir(MASKS)):
    m, sp = load_mask(os.path.join(MASKS, f))
    mid = m.shape[2] // 2
    flags = flag_slices(m)
    lv = compute_volume(m, sp, "LV")
    rv = compute_volume(m, sp, "RV")
    hit = "MID FLAGGED" if mid in flags else "mid clean"
    print(f"{f:28s} LV={lv:6.1f} mL  RV={rv:6.1f} mL  mid={mid:2d}  {hit:12s} flags={flags}")