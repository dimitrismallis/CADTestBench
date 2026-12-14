
import cadquery as cq

import sys, os
import math
import numpy as np
import cadquery as cq

def create_cad() -> cq.Workplane:
    # Trapezoid parameters
    base_length = 1.49593
    top_length = 0.910569
    height = 0.382114
    x_shift = 0.026423
    extrude_width = 0.589754

    # Calculate the x-coordinates for the trapezoid vertices
    # The trapezoid is centered and shifted along x-axis
    # Base is at y=0, top is at y=height
    half_base = base_length / 2.0
    half_top = top_length / 2.0

    # Vertices of the trapezoid (centered, then shifted by x_shift)
    # Bottom-left, bottom-right, top-right, top-left
    pts = [
        (-half_base + x_shift, 0),
        ( half_base + x_shift, 0),
        ( half_top + x_shift, height),
        (-half_top + x_shift, height),
    ]

    # Create the trapezoidal face on the XY plane and extrude along Z
    result = (
        cq.Workplane("XZ")
        .polyline(pts)
        .close()
        .extrude(extrude_width)
    )

    return result

final_result = create_cad()

cq.exporters.export(final_result, "experiments/claude_agnostic_kshot_sonnet_detailed/generation_20260222_232533/generated_models/00675952/gpt_generated.stl")