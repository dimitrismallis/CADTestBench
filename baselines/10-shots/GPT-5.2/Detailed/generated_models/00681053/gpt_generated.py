
import cadquery as cq

import sys, os
import math
import numpy as np
import cadquery as cq

def create_cad()-> cq.Workplane:
    # --- Parameters (units as given) ---
    page_len = 0.46077   # along X of each cover/page
    page_wid = 0.75      # along Y of each cover/page
    page_thk = 0.048077  # along Z

    # Open angle (obtuse). This is the dihedral angle between the two "pages".
    # 150° looks like a fairly open book; adjust if desired.
    open_angle_deg = 150.0

    # We rotate each half by +/- half-angle around the spine axis (Y axis),
    # with the inside edges coincident at x=0 to create a single shared edge.
    half_angle = (180.0 - open_angle_deg) / 2.0  # how much each cover tilts from flat

    # --- Build one "page/cover" as a box, positioned so its inner edge is on x=0 ---
    # CadQuery box() is centered by default; shift by +page_len/2 so inner edge is at x=0.
    left_page = (
        cq.Workplane("XY")
        .box(page_len, page_wid, page_thk, centered=True)
        .translate((page_len / 2.0, 0.0, page_thk / 2.0))  # sit on Z=0 and inner edge at x=0
        .rotate((0, 0, 0), (0, 1, 0), +half_angle)         # rotate about Y through origin (spine line)
    )

    right_page = (
        cq.Workplane("XY")
        .box(page_len, page_wid, page_thk, centered=True)
        .translate((page_len / 2.0, 0.0, page_thk / 2.0))
        .mirror(mirrorPlane="YZ")                           # move to the other side (inner edge still at x=0)
        .rotate((0, 0, 0), (0, 1, 0), -half_angle)          # rotate about same spine axis
    )

    # Union creates the open-book solid with a single shared "spine" edge at x=0.
    final_result = left_page.union(right_page)

    return final_result

final_result = create_cad()

cq.exporters.export(final_result, "experiments/gpt_KSHOT/generation_20260228_165209/generated_models/00681053/gpt_generated.stl")