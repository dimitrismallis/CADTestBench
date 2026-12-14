
import cadquery as cq

import sys, os
import math
import numpy as np
import cadquery as cq

def create_cad()-> cq.Workplane:
    # Parameters (units as given)
    L = 0.333333   # rectangle length (X)
    W = 0.066667   # rectangle width  (Y)
    H_rect = 0.083333

    R_cyl = 0.022222
    H_cyl = 0.666667

    # Place cylinder very close to the +X edge of the rectangle
    edge_clearance = 0.001  # small offset from the edge
    cyl_x = (L / 2.0) - edge_clearance - R_cyl
    cyl_y = 0.0

    base = cq.Workplane("XY").box(L, W, H_rect, centered=True)

    # Cylinder protruding upward from the top face of the rectangle
    result = (
        base.faces(">Z").workplane()
        .center(cyl_x, cyl_y)
        .circle(R_cyl)
        .extrude(H_cyl)
    )

    return result

final_result = create_cad()

cq.exporters.export(final_result, "experiments/gpt_KSHOT/generation_20260228_165209/generated_models/00009998/gpt_generated.stl")