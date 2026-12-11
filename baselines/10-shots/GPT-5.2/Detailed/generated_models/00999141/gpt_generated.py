
import cadquery as cq

import sys, os
import math
import numpy as np
import cadquery as cq

def create_cad()-> cq.Workplane:
    # Given dimensions (units as provided)
    bottom_len = 0.628103
    top_len = 0.240157
    height = 0.722001
    top_center_shift_right = 0.009237  # relative to bottom center
    thickness = 0.011084
    final_shift_left = 0.018474

    # Define trapezium corners in XY (Z=0), then extrude +Z
    # Bottom edge centered on X=0 at y=0
    bl = (-bottom_len / 2.0, 0.0)
    br = ( bottom_len / 2.0, 0.0)

    # Top edge centered at x = top_center_shift_right, at y = height
    tl = (top_center_shift_right - top_len / 2.0, height)
    tr = (top_center_shift_right + top_len / 2.0, height)

    plate = (
        cq.Workplane("XY")
        .polyline([bl, br, tr, tl])
        .close()
        .extrude(thickness)
    )

    # Translate slightly left to center properly
    plate = plate.translate((-final_shift_left, 0.0, 0.0))

    final_result = plate
    return final_result

final_result = create_cad()

cq.exporters.export(final_result, "experiments/gpt_KSHOT/generation_20260228_165209/generated_models/00999141/gpt_generated.stl")