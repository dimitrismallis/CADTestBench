
import cadquery as cq

import sys, os
import math
import numpy as np
import cadquery as cq

def create_cad()-> cq.Workplane:
    # --- Parameters (units as given in prompt) ---
    cyl_d = 0.15
    cyl_r = cyl_d / 2.0
    cyl_h = 0.0375

    rect_len = 0.691425
    rect_w   = 0.093715
    rect_h   = 0.02625  # slightly less than cylinder height

    # --- Base cylinder (bulb) ---
    bulb = cq.Workplane("XY").circle(cyl_r).extrude(cyl_h)

    # --- Long rectangular stem, attached at the "top edge" of the circle in +Y direction ---
    # Place rectangle so its near edge is tangent to the circle at y=+cyl_r,
    # and centered in X. It extends outward in +Y.
    stem = (
        cq.Workplane("XY")
        .center(0, cyl_r + rect_len / 2.0)
        .rect(rect_w, rect_len)
        .extrude(rect_h)
    )

    # Union the two solids
    part = bulb.union(stem)

    # --- Rotate entire assembly for proper orientation ---
    # Rotate 90 degrees about X so the long axis (previously +Y) points along +Z.
    part = part.rotate((0, 0, 0), (1, 0, 0), 90)

    final_result = part
    return final_result

final_result = create_cad()

cq.exporters.export(final_result, "experiments/gpt52_agnostic_skilled_detailed/generation_20260225_155710/generated_models/00520699/gpt_generated.stl")