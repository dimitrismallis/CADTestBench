
import cadquery as cq

import sys, os
import math
import numpy as np
import cadquery as cq

def create_cad()-> cq.Workplane:
    # --- Parameters (mm) ---
    square_size = 40.0          # side length of main square
    tab_w = 6.0                 # width of side rectangles (in X direction)
    tab_h = 2.0 * tab_w         # height of side rectangles (in Y direction)
    depth = 5.0                 # extrusion depth

    half = square_size / 2.0

    # Top profile: square with two side tabs centered on the horizontal centerline (Y=0)
    profile = (
        cq.Workplane("XY")
        .rect(square_size, square_size)  # main square
        .center(-half - tab_w / 2.0, 0)  # left tab center
        .rect(tab_w, tab_h)
        .center(2 * (half + tab_w / 2.0), 0)  # move to right tab center from left tab center
        .rect(tab_w, tab_h)
        .reset()  # ensure we extrude all pending wires
    )

    final_result = profile.extrude(depth)
    return final_result

final_result = create_cad()

cq.exporters.export(final_result, "experiments/gpt52_agnostic_skilled/generation_20260217_113152/generated_models/00997065/gpt_generated.stl")