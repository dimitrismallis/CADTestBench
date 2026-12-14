
import cadquery as cq

import sys, os
import math
import numpy as np
import cadquery as cq

def create_cad()-> cq.Workplane:
    # Overall bounds: 0.75 x 0.75, thickness (extrusion height): 0.1875
    L_len = 0.75
    L_wid = 0.75
    height = 0.1875

    # Make an L by subtracting the top-right quadrant from a square.
    # This yields two legs of equal thickness: 0.375 (half of 0.75).
    cut_x = L_len / 2.0
    cut_y = L_wid / 2.0

    result = (
        cq.Workplane("XY")
        .rect(L_len, L_wid)
        .rect(cut_x, cut_y, centered=False)  # placed with lower-left at (0,0) on the sketch
        .extrude(height)
    )

    final_result = result
    return final_result

final_result = create_cad()

cq.exporters.export(final_result, "experiments/gpt_KSHOT/generation_20260228_165209/generated_models/00520150/gpt_generated.stl")