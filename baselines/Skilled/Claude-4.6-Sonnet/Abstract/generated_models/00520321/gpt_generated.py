
import cadquery as cq

import sys, os
import math
import numpy as np
import cadquery as cq

def create_cad() -> cq.Workplane:
    # --- Parameters ---
    width  = 20.0
    length = 40.0   # twice the width
    height = 12.0   # height of the main brick body

    stud_radius = 4.0    # radius of each stud cylinder
    stud_height = 3.0    # height of each stud (short)

    # The two studs sit on top of the brick, centered along the length axis
    # Spacing them symmetrically: each stud is at ±length/4 from center
    stud_offset = length / 4.0   # = 10.0

    # --- Main rectangular prism (centered at origin) ---
    brick = cq.Workplane("XY").box(length, width, height, centered=(True, True, False))

    # --- Add two studs on top ---
    # Top face is at Z = height
    # Studs are centered at (±stud_offset, 0, height)
    stud_positions = [
        (-stud_offset, 0),
        ( stud_offset, 0),
    ]

    for (sx, sy) in stud_positions:
        stud = (
            cq.Workplane("XY")
            .workplane(offset=height)
            .center(sx, sy)
            .circle(stud_radius)
            .extrude(stud_height)
        )
        brick = brick.union(stud)

    return brick

final_result = create_cad()

cq.exporters.export(final_result, "experiments/claude_agnostic_skilled_sonnet_abstract/generation_20260224_112729/generated_models/00520321/gpt_generated.stl")