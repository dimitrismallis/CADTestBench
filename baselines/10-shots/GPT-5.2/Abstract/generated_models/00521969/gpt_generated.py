
import cadquery as cq

import sys, os
import math
import numpy as np
import cadquery as cq

def create_cad()-> cq.Workplane:
    # Parameters (mm)
    side = 40.0          # overall width/height of the square
    corner_radius = 6.0  # fillet radius on the 2D profile corners
    height = 15.0        # extrusion height

    # Create a rounded-square profile (rectangle with filleted corners), then extrude
    final_result = (
        cq.Workplane("XY")
        .rect(side, side)
        .vertices()
        .fillet(corner_radius)
        .extrude(height)
    )
    return final_result

final_result = create_cad()

cq.exporters.export(final_result, "experiments/gpt52_agnostic_kshot/generation_20260217_120224/generated_models/00521969/gpt_generated.stl")