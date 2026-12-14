
import cadquery as cq

import sys, os
import math
import numpy as np
import cadquery as cq

def create_cad()-> cq.Workplane:
    # --- Parameters (mm) ---
    side = 16.0                 # square side length
    height = 30.0               # "almost twice" the side (2*16=32, so use 30)
    wall = 2.0                  # wall thickness for hollowing
    stud_h = height / 7.0       # about 1/7th of the main extrusion height
    stud_d = side * 0.6         # reasonable stud diameter relative to the top face

    # Base: elongated 1x1 brick body (square prism)
    body = cq.Workplane("XY").rect(side, side).extrude(height)

    # Hollow out from the bottom, keeping the top intact (closed top shell)
    # Cut an inner square prism that starts at the bottom and stops short of the top by 'wall'
    inner_cut = (
        cq.Workplane("XY")
        .rect(side - 2 * wall, side - 2 * wall)
        .extrude(height - wall)
    )
    body = body.cut(inner_cut)

    # Top stud: circle extruded upward from the top face
    stud = (
        body.faces(">Z")
        .workplane()
        .circle(stud_d / 2.0)
        .extrude(stud_h)
    )

    final_result = stud
    return final_result

final_result = create_cad()

cq.exporters.export(final_result, "experiments/gpt52_agnostic_kshot/generation_20260217_120224/generated_models/00520726/gpt_generated.stl")