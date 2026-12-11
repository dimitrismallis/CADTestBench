
import cadquery as cq

import sys, os
import math
import numpy as np
import cadquery as cq

def create_cad()-> cq.Workplane:
    # L-bracket parameters (mm)
    leg_x = 60.0      # overall width of the L in X
    leg_y = 50.0      # overall height of the L in Y
    thickness = 6.0   # extrusion thickness in Z
    arm = 15.0        # arm width of the L (both legs)

    # Create an L-shaped 2D profile by subtracting an inner rectangle
    l_profile = (
        cq.Workplane("XY")
        .rect(leg_x, leg_y)
        .rect(leg_x - arm, leg_y - arm)  # inner cutout
        .extrude(thickness)
    )

    final_result = l_profile
    return final_result

final_result = create_cad()

cq.exporters.export(final_result, "experiments/gpt52_agnostic_kshot/generation_20260217_120224/generated_models/00996329/gpt_generated.stl")