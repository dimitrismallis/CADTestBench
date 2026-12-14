
import cadquery as cq

import sys, os
import math
import numpy as np
import cadquery as cq

def create_cad()-> cq.Workplane:
    # --- Parameters (mm) ---
    leg_x = 40.0          # overall length in X
    leg_y = 30.0          # overall length in Y
    thickness_2d = 6.0    # width of the L "arms" in the sketch
    height = 8.0          # extrusion height in Z

    # L profile = big rectangle minus inner rectangle (offset by arm thickness)
    outer = cq.Sketch().rect(leg_x, leg_y)
    inner = cq.Sketch().rect(leg_x - 2 * thickness_2d, leg_y - 2 * thickness_2d).moved(
        (thickness_2d, thickness_2d)
    )

    l_profile = outer.face(inner, mode="s")

    # Extrude the L-shaped face
    final_result = cq.Workplane("XY").placeSketch(l_profile).extrude(height)

    return final_result

final_result = create_cad()

cq.exporters.export(final_result, "experiments/gpt52_agnostic_skilled/generation_20260217_113152/generated_models/00996329/gpt_generated.stl")