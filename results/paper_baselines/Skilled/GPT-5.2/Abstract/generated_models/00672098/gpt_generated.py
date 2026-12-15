
import cadquery as cq

import sys, os
import math
import numpy as np
import cadquery as cq

def create_cad()-> cq.Workplane:
    # --- Your CAD generation code goes here ---
    # Parameters (mm)
    outer_w = 60.0      # overall width of the U
    outer_h = 50.0      # overall height of the U
    wall = 10.0         # wall thickness
    thickness = 6.0     # extrusion thickness (small amount)

    # Build a rectangular U by subtracting an inner rectangle that is open at the top
    # Outer profile: full rectangle
    # Inner cut: rectangle shifted downward so it breaks through the top, leaving a "U"
    u_shape = (
        cq.Workplane("XY")
        .rect(outer_w, outer_h)
        .extrude(thickness)
        .faces(">Z").workplane()
        .center(0, wall / 2.0)  # shift cut upward so it doesn't remove the bottom wall
        .rect(outer_w - 2.0 * wall, outer_h - wall)
        .cutThruAll()
    )

    final_result = u_shape
    return final_result

final_result = create_cad()

cq.exporters.export(final_result, "experiments/gpt52_agnostic_skilled/generation_20260217_113152/generated_models/00672098/gpt_generated.stl")