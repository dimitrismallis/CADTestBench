
import cadquery as cq

import sys, os
import math
import numpy as np
import cadquery as cq

def create_cad() -> cq.Workplane:
    # --- Parameters ---
    rect_length = 0.333333
    rect_width  = 0.066667
    rect_height = 0.083333

    cyl_radius  = 0.022222
    cyl_height  = 0.666667

    # Place cylinder near one end of the rectangle (close to the edge)
    # Along the length axis (X), position near one end: offset from center
    # The rectangle is centered at origin, so one end is at x = rect_length/2
    # Place cylinder close to that edge, leaving ~1 radius clearance
    cyl_x = rect_length / 2 - cyl_radius * 1.2
    # Center along width (Y)
    cyl_y = 0.0

    # --- Build the rectangular base ---
    base = (
        cq.Workplane("XY")
        .box(rect_length, rect_width, rect_height, centered=(True, True, False))
    )

    # --- Build the cylinder on top of the rectangle ---
    # The top surface of the rectangle is at z = rect_height
    cylinder = (
        cq.Workplane("XY")
        .workplane(offset=rect_height)
        .center(cyl_x, cyl_y)
        .circle(cyl_radius)
        .extrude(cyl_height)
    )

    # --- Combine ---
    final_result = base.union(cylinder)

    return final_result

final_result = create_cad()

cq.exporters.export(final_result, "experiments/claude_agnostic_skilled_sonnet_detailed/generation_20260222_232431/generated_models/00009998/gpt_generated.stl")