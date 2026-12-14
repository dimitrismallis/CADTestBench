
import cadquery as cq

import sys, os
import math
import numpy as np
import cadquery as cq

def create_cad()-> cq.Workplane:
    # --- Parameters (mm) ---
    square_size = 60.0          # main square side length
    tab_width = 6.0             # small rectangle width (in X direction)
    tab_height = 2.0 * tab_width  # rectangle height (in Y direction)
    depth = 5.0                 # extrusion depth

    half_sq = square_size / 2.0
    half_tab_h = tab_height / 2.0

    # Build a closed top profile: square + two side tabs (rectangles)
    # Tabs are centered on the square's horizontal centerline (Y=0),
    # and attached to the left and right edges of the square.
    profile = (
        cq.Workplane("XY")
        .rect(square_size, square_size)
        .rect(tab_width, tab_height, centered=True)
        .translate((half_sq + tab_width / 2.0, 0.0, 0.0))  # right tab
        .union(
            cq.Workplane("XY")
            .rect(tab_width, tab_height, centered=True)
            .translate((-half_sq - tab_width / 2.0, 0.0, 0.0))  # left tab
        )
    )

    # Extrude to create the final solid
    final_result = profile.extrude(depth)

    return final_result

final_result = create_cad()

cq.exporters.export(final_result, "experiments/gpt52_agnostic_kshot/generation_20260217_120224/generated_models/00997065/gpt_generated.stl")