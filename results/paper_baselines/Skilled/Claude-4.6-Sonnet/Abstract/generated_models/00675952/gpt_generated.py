
import cadquery as cq

import sys, os
import math
import numpy as np
import cadquery as cq

def create_cad() -> cq.Workplane:
    # Trapezoid parameters
    bottom_width = 60.0   # width of the bottom edge
    top_width    = 40.0   # width of the top edge
    height       = 30.0   # height of the trapezoid (in 2D)
    depth        = 20.0   # extrusion depth

    # Compute the four corners of the trapezoid (centered on origin)
    half_bottom = bottom_width / 2.0
    half_top    = top_width    / 2.0

    # Vertices (counter-clockwise):
    #   bottom-left, bottom-right, top-right, top-left
    pts = [
        (-half_bottom,  0.0),
        ( half_bottom,  0.0),
        ( half_top,     height),
        (-half_top,     height),
    ]

    # Build the trapezoid profile and extrude it
    final_result = (
        cq.Workplane("XY")
        .moveTo(*pts[0])
        .lineTo(*pts[1])
        .lineTo(*pts[2])
        .lineTo(*pts[3])
        .close()
        .extrude(depth)
    )

    return final_result

final_result = create_cad()

cq.exporters.export(final_result, "experiments/claude_agnostic_skilled_sonnet_abstract/generation_20260224_112729/generated_models/00675952/gpt_generated.stl")