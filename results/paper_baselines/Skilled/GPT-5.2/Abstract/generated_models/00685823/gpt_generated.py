
import cadquery as cq

import sys, os
import math
import numpy as np
import cadquery as cq

def create_cad()-> cq.Workplane:
    # --- Parameters ---
    block_size = 40.0      # square side length
    thickness  = 10.0      # extrusion height
    cut_radius = 12.0      # radius of the circular corner cutout

    # Build a square plate and subtract a circle centered at the top-right corner.
    # With a centered square, the top-right corner is at (block_size/2, block_size/2).
    half = block_size / 2.0

    final_result = (
        cq.Workplane("XY")
        # square sketch
        .rect(block_size, block_size)
        # circular cutout (quadrant removed from top-right corner)
        .center(half, half)
        .circle(cut_radius)
        # extrude with the circle as a cut (combine="cut")
        .extrude(thickness, combine="cut")
    )

    return final_result

final_result = create_cad()

cq.exporters.export(final_result, "experiments/gpt52_agnostic_skilled/generation_20260217_113152/generated_models/00685823/gpt_generated.stl")