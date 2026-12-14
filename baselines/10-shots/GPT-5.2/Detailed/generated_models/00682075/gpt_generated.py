
import cadquery as cq

import sys, os
import math
import numpy as np
import cadquery as cq

def create_cad()-> cq.Workplane:
    # Dimensions (units as given)
    L1 = 0.75
    W = 0.5
    step = 0.25
    L2 = L1 - step
    L3 = L1 - 2 * step
    h_step = 0.25          # height of each step in the 2D side profile
    extrude_depth = 0.25   # 3D extrusion distance

    # Build a closed "stair-step" side profile from three connected rectangles
    # Profile lies in XY: X = length direction, Y = stacked step heights.
    # Bottom step spans x:[0,L1], y:[0,h_step]
    # Middle step spans x:[0,L2], y:[h_step,2*h_step]
    # Top step spans x:[0,L3], y:[2*h_step,3*h_step]
    pts = [
        (0.0, 0.0),
        (L1, 0.0),
        (L1, h_step),
        (L2, h_step),
        (L2, 2 * h_step),
        (L3, 2 * h_step),
        (L3, 3 * h_step),
        (0.0, 3 * h_step),
    ]

    profile = (
        cq.Workplane("XY")
        .polyline(pts)
        .close()
    )

    # Extrude the profile by 0.25 units to create the 3D pedestal
    pedestal = profile.extrude(extrude_depth)

    # Translate to requested final position
    final_result = pedestal.translate((0.375, -0.25, -0.020659))
    return final_result

final_result = create_cad()

cq.exporters.export(final_result, "experiments/gpt_KSHOT/generation_20260228_165209/generated_models/00682075/gpt_generated.stl")