
import cadquery as cq

import sys, os
import math
import numpy as np
import cadquery as cq

def create_cad() -> cq.Workplane:
    # Dimensions
    rect_length = 80.0
    rect_width = 20.0
    rect_height = 5.0

    cyl_radius = 4.0
    cyl_height = 10.0
    cyl_spacing = 12.0  # center-to-center distance between the two cylinders

    # Create the base rectangle (centered at origin)
    base = (
        cq.Workplane("XY")
        .rect(rect_length, rect_width)
        .extrude(rect_height)
    )

    # Place two small cylinders on one end of the rectangle (the +X end)
    # The rectangle spans from -rect_length/2 to +rect_length/2 in X
    # Place cylinders near the +X end, centered in Y with spacing
    cyl_x = rect_length / 2 - cyl_radius * 2  # inset slightly from the end
    cyl_y1 = -cyl_spacing / 2
    cyl_y2 =  cyl_spacing / 2

    cylinders = (
        cq.Workplane("XY")
        .workplane(offset=rect_height)  # start from top of the base rectangle
        .pushPoints([(cyl_x, cyl_y1), (cyl_x, cyl_y2)])
        .circle(cyl_radius)
        .extrude(cyl_height)
    )

    # Combine base and cylinders
    result = base.union(cylinders)

    return result

final_result = create_cad()

cq.exporters.export(final_result, "experiments/claude_agnostic_kshot_sonnet/generation_20260221_165625/generated_models/00986814/gpt_generated.stl")