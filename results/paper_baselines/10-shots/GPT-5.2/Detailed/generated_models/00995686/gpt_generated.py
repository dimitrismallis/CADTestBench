
import cadquery as cq

import sys, os
import math
import numpy as np
import cadquery as cq

def create_cad()-> cq.Workplane:
    # Parameters (units as provided)
    od = 0.702675
    wall = 0.049281
    width = 0.75

    r_outer = od / 2.0
    r_inner = r_outer - wall
    if r_inner <= 0:
        raise ValueError("Wall thickness too large; inner radius must be > 0.")

    # Base hollow cylinder (axis along Z by default)
    pipe = (
        cq.Workplane("XY")
        .circle(r_outer)
        .circle(r_inner)
        .extrude(width)
    )

    # Box cutter:
    # - X size = cylinder diameter (height)
    # - Y size = cylinder diameter (depth)
    # - Z size = cylinder width
    # Position it so it intersects the cylinder and removes a "sector-like" chunk.
    # Here we shift the box in +X so the plane x=0 acts like a chord cut through the pipe.
    cutter = (
        cq.Workplane("XY")
        .transformed(offset=(r_outer, 0, width / 2.0))
        .box(od, od, width, centered=(True, True, True))
    )

    final_result = pipe.cut(cutter)
    return final_result

final_result = create_cad()

cq.exporters.export(final_result, "experiments/gpt_KSHOT/generation_20260228_165209/generated_models/00995686/gpt_generated.stl")