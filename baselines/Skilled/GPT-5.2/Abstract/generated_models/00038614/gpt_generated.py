
import cadquery as cq

import sys, os
import math
import numpy as np
import cadquery as cq

def create_cad()-> cq.Workplane:
    # --- Your CAD generation code goes here ---
    # Parameters (mm)
    outer_size = 80.0     # outside width/height of the square frame
    frame_width = 10.0    # thickness of the frame ring (in XY)
    height = 8.0          # extrusion height in Z

    inner_size = outer_size - 2.0 * frame_width
    if inner_size <= 0:
        raise ValueError("frame_width is too large; inner opening would be non-positive.")

    final_result = (
        cq.Workplane("XY")
        .rect(outer_size, outer_size)
        .rect(inner_size, inner_size)   # second rect becomes an inner wire (hole)
        .extrude(height)
    )

    return final_result

final_result = create_cad()

cq.exporters.export(final_result, "experiments/gpt52_agnostic_skilled/generation_20260217_113152/generated_models/00038614/gpt_generated.stl")