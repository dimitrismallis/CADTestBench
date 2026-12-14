
import cadquery as cq

import sys, os
import math
import numpy as np
import cadquery as cq

def create_cad()-> cq.Workplane:
    # --- Parameters (mm) ---
    base_w = 80.0
    base_h = 20.0

    step2_w = 55.0
    step2_h = 18.0

    step3_w = 30.0
    step3_h = 14.0

    extrude_depth = 60.0  # thickness in Y direction

    # --- Build a single closed side profile (in XY), then extrude along +Z ---
    # Profile is centered on X=0, starts at y=0 (bottom), and steps upward.
    x0 = -base_w / 2.0
    x1 = -step2_w / 2.0
    x2 = -step3_w / 2.0
    x3 = step3_w / 2.0
    x4 = step2_w / 2.0
    x5 = base_w / 2.0

    y0 = 0.0
    y1 = base_h
    y2 = base_h + step2_h
    y3 = base_h + step2_h + step3_h

    profile = (
        cq.Workplane("XY")
        .moveTo(x0, y0)
        .lineTo(x5, y0)   # bottom edge
        .lineTo(x5, y1)   # up to top of base
        .lineTo(x4, y1)   # in to step2 width
        .lineTo(x4, y2)   # up to top of step2
        .lineTo(x3, y2)   # in to step3 width
        .lineTo(x3, y3)   # up to top of step3
        .lineTo(x2, y3)   # across top of step3
        .lineTo(x2, y2)   # down to top of step2
        .lineTo(x1, y2)   # out to step2 width (left)
        .lineTo(x1, y1)   # down to top of base
        .lineTo(x0, y1)   # out to base width (left)
        .close()
    )

    # Extrude the side profile to create the 3D pedestal
    final_result = profile.extrude(extrude_depth)

    return final_result

final_result = create_cad()

cq.exporters.export(final_result, "experiments/gpt52_agnostic_skilled/generation_20260217_113152/generated_models/00682075/gpt_generated.stl")