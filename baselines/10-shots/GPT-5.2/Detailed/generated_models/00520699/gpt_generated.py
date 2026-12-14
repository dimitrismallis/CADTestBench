
import cadquery as cq

import sys, os
import math
import numpy as np
import cadquery as cq

def create_cad()-> cq.Workplane:
    # Units are arbitrary "units" as given in the prompt.

    # --- Parameters ---
    cyl_d = 0.15
    cyl_r = cyl_d / 2.0
    cyl_h = 0.0375

    rect_len = 0.691425
    rect_w = 0.093715
    rect_h = 0.02625  # slightly less than cylinder height

    # Place rectangle so its left edge is tangent to the circle at +X edge,
    # centered in Y, and sitting on the same base (Z=0)
    rect_center_x = cyl_r + rect_len / 2.0

    # --- Build geometry ---
    bulb = cq.Workplane("XY").circle(cyl_r).extrude(cyl_h)

    stem = (
        cq.Workplane("XY")
        .center(rect_center_x, 0)
        .rect(rect_len, rect_w)
        .extrude(rect_h)
    )

    result = bulb.union(stem)

    # --- Rotate entire assembly for orientation ---
    # Rotate 90 degrees about X so the "height" axis points along +Y (typical lying-down thermometer).
    result = result.rotate((0, 0, 0), (1, 0, 0), 90)

    return result

final_result = create_cad()

cq.exporters.export(final_result, "experiments/gpt_KSHOT/generation_20260228_165209/generated_models/00520699/gpt_generated.stl")