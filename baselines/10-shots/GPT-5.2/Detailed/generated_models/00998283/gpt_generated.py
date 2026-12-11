
import cadquery as cq

import sys, os
import math
import numpy as np
import cadquery as cq

def create_cad()-> cq.Workplane:
    # Trapezium (isosceles trapezoid) dimensions
    base_len = 0.3
    top_len = 0.225
    trap_h = 0.1875
    prism_len = 0.75

    # Center the trapezium about the origin in XY:
    # Place it so the mid-height is at Y=0, with bottom at y=-h/2 and top at y=+h/2.
    y_bot = -trap_h / 2.0
    y_top =  trap_h / 2.0

    pts = [
        (-base_len / 2.0, y_bot),  # bottom-left
        ( base_len / 2.0, y_bot),  # bottom-right
        ( top_len  / 2.0, y_top),  # top-right
        (-top_len  / 2.0, y_top),  # top-left
    ]

    result = (
        cq.Workplane("XY")
        .polyline(pts)
        .close()
        .extrude(prism_len)  # extrude along +Z
    )

    return result

final_result = create_cad()

cq.exporters.export(final_result, "experiments/gpt_KSHOT/generation_20260228_165209/generated_models/00998283/gpt_generated.stl")