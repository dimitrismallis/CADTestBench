
import cadquery as cq

import sys, os
import math
import numpy as np
import cadquery as cq

def create_cad()-> cq.Workplane:
    # Dimensions in meters
    length_x = 0.06   # along X
    width_y  = 0.06   # along Y
    height_z = 0.75   # extrusion height along +Z

    padding = 0.0045  # wall thickness on all sides

    inner_x = length_x - 2 * padding
    inner_y = width_y - 2 * padding
    if inner_x <= 0 or inner_y <= 0:
        raise ValueError("Padding is too large for the given outer dimensions.")

    # Create a rectangular tube (pipe)
    final_result = (
        cq.Workplane("XY")
        .rect(length_x, width_y)
        .rect(inner_x, inner_y)
        .extrude(height_z)
    )

    return final_result

final_result = create_cad()

cq.exporters.export(final_result, "experiments/gpt_KSHOT/generation_20260228_165209/generated_models/00670259/gpt_generated.stl")