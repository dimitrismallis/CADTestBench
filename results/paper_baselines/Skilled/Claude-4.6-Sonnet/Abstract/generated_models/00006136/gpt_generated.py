
import cadquery as cq

import sys, os
import math
import numpy as np
import cadquery as cq

def create_cad() -> cq.Workplane:
    # --- Parameters ---
    base   = 40.0   # length of the horizontal leg
    height = 30.0   # length of the vertical leg
    depth  = 10.0   # extrusion depth

    # --- Build the right-triangle profile on the XY plane ---
    # Vertices:
    #   A = (0, 0)        — right-angle corner
    #   B = (base, 0)     — end of horizontal leg
    #   C = (0, height)   — end of vertical leg
    result = (
        cq.Workplane("XY")
        .moveTo(0, 0)
        .lineTo(base, 0)
        .lineTo(0, height)
        .close()          # closes back to (0, 0), forming the hypotenuse
        .extrude(depth)
    )

    return result

final_result = create_cad()

cq.exporters.export(final_result, "experiments/claude_agnostic_skilled_sonnet_abstract/generation_20260224_112729/generated_models/00006136/gpt_generated.stl")