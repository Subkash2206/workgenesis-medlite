import numpy as np
import nibabel as nib
from scipy import ndimage

LABELS = {"RV": 1, "MYO": 2, "LV": 3}


def load_mask(path):
    """Load a NIfTI mask. Returns (mask array, voxel spacing in mm)."""
    img = nib.load(path)
    mask = np.asarray(img.dataobj).astype(np.int16)
    spacing = img.header.get_zooms()[:3]
    return mask, spacing


def compute_volume(mask, spacing, label):
    """Volume of one structure in mL."""
    voxel_ml = float(np.prod(spacing)) / 1000.0
    return float((mask == LABELS[label]).sum() * voxel_ml)


def components_per_slice(mask, label):
    """Number of connected pieces of a label on each slice (should be 0 or 1)."""
    out = {}
    for z in range(mask.shape[2]):
        _, n = ndimage.label(mask[:, :, z] == LABELS[label])
        out[z] = n
    return out


def lv_enclosure(mask, z):
    """Fraction of the LV boundary that touches myocardium on slice z.
    Close to 1.0 is normal. Low values mean swapped labels or a badly broken ring."""
    lv = mask[:, :, z] == LABELS["LV"]
    if lv.sum() == 0:
        return None
    border = ndimage.binary_dilation(lv) & ~lv
    if border.sum() == 0:
        return None
    return float((mask[:, :, z][border] == LABELS["MYO"]).mean())


def ring_broken(mask, z):
    """True if the myocardium ring doesn't fully enclose the LV on slice z.
    Fills the holes of the myo ring; if the LV isn't inside the filled region,
    the ring has a gap."""
    lv = mask[:, :, z] == LABELS["LV"]
    myo = mask[:, :, z] == LABELS["MYO"]
    if lv.sum() == 0 or myo.sum() == 0:
        return False
    filled = ndimage.binary_fill_holes(myo)
    inside = (lv & filled).sum() / lv.sum()
    return inside < 0.95


def flag_slices(mask, enclosure_thresh=0.9):
    """Slices with a structural problem, and why.
    RV is skipped in the component check because it can legitimately
    appear in 2 pieces near the base."""
    flags = {}
    for label in ["LV", "MYO"]:
        for z, n in components_per_slice(mask, label).items():
            if n > 1:
                flags.setdefault(z, []).append(f"{label} split into {n} pieces")
    for z in range(mask.shape[2]):
        if ring_broken(mask, z):
            flags.setdefault(z, []).append("MYO ring broken")
        e = lv_enclosure(mask, z)
        if e is not None and e < enclosure_thresh:
            flags.setdefault(z, []).append(f"LV only {e:.0%} enclosed by MYO")
    return flags


def new_flags(mask, clean_mask):
    """Flags present in `mask` that are NOT present in the clean version
    of the same patient. Removes real anatomy (e.g. apex quirks) from the count."""
    base = flag_slices(clean_mask)
    cur = flag_slices(mask)
    out = {}
    for z, reasons in cur.items():
        extra = [r for r in reasons if r not in base.get(z, [])]
        if extra:
            out[z] = extra
    return out