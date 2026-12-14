
import cadquery as cq

import sys, os
import math
import numpy as np
import cadquery as cq

def create_cad() -> cq.Workplane:
    # Trapezoid dimensions
    bottom_width = 60  # mm - longer base
    top_width    = 30  # mm - shorter base
    height       = 40  # mm - height of the trapezoid face
    depth        = 50  # mm - extrusion depth

    # Define the four corners of the trapezoid (centred on the origin)
    # Bottom edge centred at y=0, top edge centred at y=height
    half_bottom = bottom_width / 2
    half_top    = top_width    / 2

    pts = [
        (-half_bottom,  0),      # bottom-left
        ( half_bottom,  0),      # bottom-right
        ( half_top,     height), # top-right
        (-half_top,     height), # top-left
    ]

    result = (
        cq.Workplane("XY")
        .polyline(pts)
        .close()
        .extrude(depth)
    )

    return result

final_result = create_cad()

cq.exporters.export(final_result, "experiments/claude_agnostic_kshot_sonnet/generation_20260221_165625/generated_models/00675952/gpt_generated.stl")