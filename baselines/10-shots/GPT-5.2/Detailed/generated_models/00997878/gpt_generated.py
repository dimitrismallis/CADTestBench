
import cadquery as cq

import sys, os
import math
import numpy as np
import cadquery as cq

def create_cad()-> cq.Workplane:
    # --- Parameters (units as given) ---
    block_len = 0.448905   # X
    block_wid = 0.75       # Y
    block_depth = 0.136861 # Z

    hole_len = 0.328467    # X
    hole_wid = 0.229927    # Y
    gap_between_holes = 0.104015  # gap between the two holes along X

    # Rounded corner radius for holes (chosen to be "rounded corners" but not overly large)
    hole_corner_r = min(hole_wid, hole_len) * 0.15

    # Compute hole center positions so the gap between their inner faces equals gap_between_holes
    hole_center_offset_x = (gap_between_holes / 2.0) + (hole_len / 2.0)

    # --- Build ---
    result = (
        cq.Workplane("XY")
        # Outer block profile
        .rect(block_len, block_wid)
        # Create two symmetric rounded-rectangle holes on the same sketch
        .pushPoints([(-hole_center_offset_x, 0.0), (hole_center_offset_x, 0.0)])
        .rect(hole_len, hole_wid)
        .vertices()
        .fillet(hole_corner_r)
        # Extrude; the inner profiles become cut-through voids automatically in this operation
        .extrude(block_depth)
    )

    return result

final_result = create_cad()

cq.exporters.export(final_result, "experiments/gpt_KSHOT/generation_20260228_165209/generated_models/00997878/gpt_generated.stl")