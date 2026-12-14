
import cadquery as cq

import sys, os
import math
import numpy as np
import cadquery as cq

def create_cad()-> cq.Workplane:
    # Parameters (mm)
    block_size = 60.0      # square side length
    thickness = 20.0       # extrusion height
    cut_radius = 20.0      # radius of the circular cutout (quarter-circle removed)

    # Build a square plate and remove a quarter-circle from the top-right corner
    # Square is centered at origin, so its top-right corner is at (block_size/2, block_size/2)
    half = block_size / 2.0
    corner_x, corner_y = half, half

    result = (
        cq.Workplane("XY")
        .rect(block_size, block_size)
        .circle(cut_radius, center=(corner_x, corner_y))  # circle centered at the corner
        .extrude(thickness)
    )

    return result

final_result = create_cad()

cq.exporters.export(final_result, "experiments/gpt52_agnostic_kshot/generation_20260217_120224/generated_models/00685823/gpt_generated.stl")