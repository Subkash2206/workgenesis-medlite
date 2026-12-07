import os, numpy as np, nibabel as nib
from scipy import ndimage

RAW = r"data\raw\ACDC\database\training"
OUT = r"data\masks"
os.makedirs(OUT, exist_ok=True)

def save(arr, ref, name):
    nib.save(nib.Nifti1Image(arr.astype(np.int16), ref.affine, ref.header), os.path.join(OUT, name))

for i in range(1, 6):
    pid = f"patient{i:03d}"
    ref = nib.load(os.path.join(RAW, pid, f"{pid}_frame01_gt.nii.gz"))
    m = np.asarray(ref.dataobj).astype(np.int16)
    mid = m.shape[2] // 2
    save(m, ref, f"{pid}_clean.nii.gz")

    # 1) hole: delete a chunk of myocardium on the middle slice -> LV leaks to background
    h = m.copy()
    myo = np.argwhere(h[:, :, mid] == 2)
    if len(myo):
        cx, cy = myo[len(myo) // 2]
        h[max(cx-4,0):cx+4, max(cy-4,0):cy+4, mid][h[max(cx-4,0):cx+4, max(cy-4,0):cy+4, mid] == 2] = 0
    save(h, ref, f"{pid}_hole.nii.gz")

    # 2) stray blob: a small disconnected LV island far from the heart
    b = m.copy()
    b[5:10, 5:10, mid] = 3
    save(b, ref, f"{pid}_blob.nii.gz")

    # 3) swap: LV and RV labels swapped on the middle slice
    s = m.copy()
    sl = s[:, :, mid].copy()
    sl[m[:, :, mid] == 1] = 3
    sl[m[:, :, mid] == 3] = 1
    s[:, :, mid] = sl
    save(s, ref, f"{pid}_swap.nii.gz")

print("done:", sorted(os.listdir(OUT)))