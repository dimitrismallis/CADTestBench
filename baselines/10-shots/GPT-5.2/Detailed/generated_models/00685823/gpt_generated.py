
import cadquery as cq

import sys, os
import math
import numpy as np
import cadquery as cq

def create_cad()-> cq.Workplane:
    # Dimensions (units as provided)
    length = 0.668421
    width = 0.334211
    height = 0.668421

    # Circular cutout: diameter is 70% of 0.375
    cutout_diam = 0.375 * 0.70  # = 0.2625
    cutout_rad = cutout_diam / 2.0

    # Build a rectangle centered at origin, then remove a quarter-circle at top-right corner
    result = (
        cq.Workplane("XY")
        .rect(length, width)
        .vertices(">X and >Y")          # select top-right corner vertex of the rectangle
        .circle(cutout_rad)             # circle centered on that corner -> leaves a quadrant inside the rectangle
        .cutThruAll()                   # cut the quadrant from the 2D profile (sketch-level cut)
    )

    # Extrude to 3D
    final_result = result.extrude(height)

    return final_result

final_result = create_cad()

cq.exporters.export(final_result, "experiments/gpt_KSHOT/generation_20260228_165209/generated_models/00685823/gpt_generated.stl")