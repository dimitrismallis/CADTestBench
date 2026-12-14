
import cadquery as cq

import sys, os
import math
import numpy as np
import cadquery as cq

def create_cad()-> cq.Workplane:
    # --- Your CAD generation code goes here ---
    # Parameters (mm)
    leg_x = 60.0      # overall length in X
    leg_y = 50.0      # overall length in Y
    thickness = 12.0  # width of the L "arms"
    height = 20.0     # extrusion height in Z

    # Create an L profile by subtracting an inner rectangle from an outer rectangle
    outer = cq.Workplane("XY").rect(leg_x, leg_y)
    inner = (
        cq.Workplane("XY")
        .center(thickness / 2.0, thickness / 2.0)  # shift so material remains on -X and -Y sides
        .rect(leg_x - thickness, leg_y - thickness)
    )

    final_result = outer.extrude(height).cut(inner.extrude(height))

    return final_result

final_result = create_cad()

cq.exporters.export(final_result, "experiments/gpt52_agnostic_skilled/generation_20260217_113152/generated_models/00520150/gpt_generated.stl")