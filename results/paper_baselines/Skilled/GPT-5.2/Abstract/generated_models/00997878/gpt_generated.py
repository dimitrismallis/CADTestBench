
import cadquery as cq

import sys, os
import math
import numpy as np
import cadquery as cq

def create_cad()-> cq.Workplane:
    # --- Parameters (mm, but relative proportions matter) ---
    H = 60.0                 # base rectangle height
    W = 2.0 * H              # width is twice height
    depth = 0.25 * H         # extrude depth

    # Hole proportions
    hole_w = (5.0 / 12.0) * W
    hole_h = (7.0 / 10.0) * H

    # Layout: keep a reasonable web between holes and outer walls
    side_margin = (W - 2.0 * hole_w) / 3.0   # left, middle, right margins equal
    hole_center_offset_x = (side_margin / 2.0) + (hole_w / 2.0)

    # Rounded corners for holes
    fillet_r = 0.12 * min(hole_w, hole_h)

    # --- Model ---
    # Make the outer block, then cut two rounded-rectangle holes through
    block = cq.Workplane("XY").rect(W, H).extrude(depth)

    holes = (
        cq.Workplane("XY")
        .pushPoints([(-hole_center_offset_x, 0.0), (hole_center_offset_x, 0.0)])
        .rect(hole_w, hole_h)
        .extrude(depth, combine=False)
        .edges("|Z").fillet(fillet_r)  # round the vertical edges -> rounded rectangle holes
    )

    final_result = block.cut(holes)
    return final_result

final_result = create_cad()

cq.exporters.export(final_result, "experiments/gpt52_agnostic_skilled/generation_20260217_113152/generated_models/00997878/gpt_generated.stl")