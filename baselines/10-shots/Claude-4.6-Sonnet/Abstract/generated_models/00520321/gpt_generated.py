
import cadquery as cq

import sys, os
import math
import numpy as np
import cadquery as cq

def create_cad() -> cq.Workplane:
    # Dimensions for the rectangular prism (lego block body)
    width = 20      # mm
    length = 40     # mm (twice the width)
    height = 12     # mm

    # Stud (cylinder) dimensions — 1/4 the size of the rectangular prism
    # Interpret "1/4 the size" as 1/4 of the width for diameter and 1/4 of height for stud height
    stud_radius = width / 4       # 5mm radius (diameter = 10mm = width/2)
    stud_height = height / 4      # 3mm tall

    # Create the main rectangular prism (centered at origin)
    body = (
        cq.Workplane("XY")
        .box(length, width, height)
    )

    # The bottom face of the body is at Z = -height/2
    # Studs connect at the bottom center, symmetric along the length axis
    # Place two studs symmetrically along the length (X axis), centered in Y
    # Offset each stud by 1/4 of the length from center so they are symmetric
    stud_offset = length / 4   # 10mm from center along X

    # Build studs extending downward from the bottom face
    # Bottom of body is at Z = -height/2, studs go further down
    stud_z_bottom = -height / 2 - stud_height
    stud_z_center = stud_z_bottom + stud_height / 2

    stud1 = (
        cq.Workplane("XY")
        .workplane(offset=stud_z_center)
        .center(-stud_offset, 0)
        .circle(stud_radius)
        .extrude(stud_height)
    )

    stud2 = (
        cq.Workplane("XY")
        .workplane(offset=stud_z_center)
        .center(stud_offset, 0)
        .circle(stud_radius)
        .extrude(stud_height)
    )

    # Combine body and studs
    result = body.union(stud1).union(stud2)

    return result

final_result = create_cad()

cq.exporters.export(final_result, "experiments/claude_agnostic_kshot_sonnet/generation_20260221_165625/generated_models/00520321/gpt_generated.stl")