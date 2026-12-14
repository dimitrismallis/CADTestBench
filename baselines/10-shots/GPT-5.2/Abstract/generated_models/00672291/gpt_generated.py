
import cadquery as cq

import sys, os
import math
import numpy as np
import cadquery as cq

def create_cad()-> cq.Workplane:
    # Long L-shaped bracket made by sketching an "L" profile on XY and extruding in +Z.
    # Dimensions (mm)
    leg_x = 200.0      # overall length of the long horizontal leg (X direction)
    leg_y = 80.0       # overall length of the vertical leg (Y direction)
    thickness = 12.0   # wall thickness of the L profile (in the sketch)
    height = 10.0      # extrusion height (Z direction)

    # Create an L profile by subtracting an inner rectangle from an outer rectangle
    outer = cq.Workplane("XY").rect(leg_x, leg_y)
    inner = (
        cq.Workplane("XY")
        .center(thickness, thickness)  # shift so the inner cut leaves thickness on left and bottom
        .rect(leg_x - 2 * thickness, leg_y - 2 * thickness)
    )

    l_profile = outer.cut(inner)

    final_result = l_profile.extrude(height)
    return final_result

final_result = create_cad()

cq.exporters.export(final_result, "experiments/gpt52_agnostic_kshot/generation_20260217_120224/generated_models/00672291/gpt_generated.stl")