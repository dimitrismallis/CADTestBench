
import cadquery as cq

import sys, os
import math
import numpy as np
import cadquery as cq

def create_cad()-> cq.Workplane:
    # --- Parameters (mm) ---
    leg_x = 60.0          # overall width of the L footprint in X
    leg_y = 50.0          # overall height of the L footprint in Y
    thickness = 12.0      # arm thickness (width of each leg)
    extrude_h = 20.0      # extrusion height in +Z

    # Create an L profile by subtracting an inner rectangle from an outer rectangle
    outer = cq.Workplane("XY").rect(leg_x, leg_y)
    inner = cq.Workplane("XY").rect(leg_x - thickness, leg_y - thickness).translate((thickness/2, thickness/2, 0))

    l_profile = outer.cut(inner)

    final_result = l_profile.extrude(extrude_h)
    return final_result

final_result = create_cad()

cq.exporters.export(final_result, "experiments/gpt52_agnostic_kshot/generation_20260217_120224/generated_models/00520150/gpt_generated.stl")