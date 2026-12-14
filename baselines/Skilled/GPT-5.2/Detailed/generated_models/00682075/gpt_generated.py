
import cadquery as cq

import sys, os
import math
import numpy as np
import cadquery as cq

def create_cad()-> cq.Workplane:
    # --- Parameters (units as given in prompt) ---
    base_len = 0.75
    step_drop = 0.25
    step_h = 0.5          # each step height in the side profile
    extrude_thk = 0.25    # extrusion thickness

    l1 = base_len
    l2 = base_len - step_drop
    l3 = base_len - 2 * step_drop

    # Build a single closed side profile as a stepped polygon (three connected rectangles)
    # Coordinate system for profile: X = length, Y = height (stacked steps)
    # Outline points (counter-clockwise):
    pts = [
        (0.0, 0.0),
        (l1, 0.0),
        (l1, step_h),
        (l2, step_h),
        (l2, 2 * step_h),
        (l3, 2 * step_h),
        (l3, 3 * step_h),
        (0.0, 3 * step_h),
    ]

    pedestal = (
        cq.Workplane("XY")
        .polyline(pts)
        .close()
        .extrude(extrude_thk)
        .translate((0.375, -0.25, -0.020659))
    )

    final_result = pedestal
    return final_result

final_result = create_cad()

cq.exporters.export(final_result, "experiments/gpt52_agnostic_skilled_detailed/generation_20260225_155710/generated_models/00682075/gpt_generated.stl")