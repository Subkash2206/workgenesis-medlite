Hi,

Before this cardiac MRI segmentation goes into our volumetric analysis, I need a quick QA check.
The attached mask (patient005_clean.nii.gz) is an end-diastolic short-axis segmentation with labels
1 = right ventricle, 2 = myocardium, 3 = left ventricle.

Please:
1. Report the LV and RV volumes in mL.
2. Identify any slices where the segmentation is anatomically implausible, and say what is wrong.
3. Classify the main issue as one of: none, ring_break, stray_component, label_swap.
4. Write a short QA note (3-5 sentences) saying whether the mask is usable as is, and what should be fixed.

Return a JSON file with fields: lv_ml, rv_ml, flagged_slices (list of slice indices),
issue_type, qa_note.

Thanks
