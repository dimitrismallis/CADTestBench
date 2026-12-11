
import cadquery as cq

import sys, os
import math
import numpy as np
import cadquery as cq

def create_cad()-> cq.Workplane:
    # Square frame parameters (mm)
    outer_size = 100.0   # outside width/height of the frame
    frame_width = 15.0   # thickness of the frame ring (border width)
    thickness = 8.0      # extrusion height in Z

    inner_size = outer_size - 2.0 * frame_width
    if inner_size <= 0:
        raise ValueError("frame_width is too large for the given outer_size.")

    # Create a square ring by extruding an outer square with an inner square cutout
    final_result = (
        cq.Workplane("XY")
        .rect(outer_size, outer_size)
        .rect(inner_size, inner_size)
        .extrude(thickness)
    )
    return final_result

final_result = create_cad()

cq.exporters.export(final_result, "experiments/gpt52_agnostic_kshot/generation_20260217_120224/generated_models/00038614/gpt_generated.stl")