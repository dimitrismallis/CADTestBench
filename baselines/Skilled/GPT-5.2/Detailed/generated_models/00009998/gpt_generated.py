
import cadquery as cq

import sys, os
import math
import numpy as np
import cadquery as cq

def create_cad()-> cq.Workplane:
    # --- Parameters (units as given in prompt) ---
    rect_len = 0.333333
    rect_wid = 0.066667
    rect_h   = 0.083333

    cyl_r = 0.022222
    cyl_h = 0.666667

    # Place cylinder on one side, very close to the edge (slight inset to avoid coplanar issues)
    inset = 0.001  # small offset from the exact edge
    cyl_x = rect_len / 2 - cyl_r - inset
    cyl_y = 0.0

    # --- Base rectangle (extruded) ---
    base = cq.Workplane("XY").rect(rect_len, rect_wid).extrude(rect_h)

    # --- Cylinder protruding from the top surface ---
    cyl = (
        base.faces(">Z")
        .workplane(centerOption="CenterOfMass")
        .center(cyl_x, cyl_y)
        .circle(cyl_r)
        .extrude(cyl_h)
    )

    final_result = cyl
    return final_result

final_result = create_cad()

cq.exporters.export(final_result, "experiments/gpt52_agnostic_skilled_detailed/generation_20260225_155710/generated_models/00009998/gpt_generated.stl")