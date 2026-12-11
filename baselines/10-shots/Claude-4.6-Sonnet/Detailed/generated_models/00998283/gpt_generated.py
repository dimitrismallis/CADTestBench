
import cadquery as cq

import sys, os
import math
import numpy as np
import cadquery as cq

def create_cad() -> cq.Workplane:
    # Trapezoid dimensions
    base_length = 0.3
    top_length = 0.225
    trap_height = 0.1875
    extrude_length = 0.75

    # Calculate x offsets for the isosceles trapezoid
    # Centered at origin
    half_base = base_length / 2
    half_top = top_length / 2
    half_height = trap_height / 2

    # Define the 4 vertices of the isosceles trapezoid (centered at origin)
    # Bottom edge (base) at y = -half_height
    # Top edge at y = +half_height
    pts = [
        (-half_base, -half_height),  # bottom-left
        ( half_base, -half_height),  # bottom-right
        ( half_top,   half_height),  # top-right
        (-half_top,   half_height),  # top-left
    ]

    result = (
        cq.Workplane("XY")
        .polyline(pts)
        .close()
        .extrude(extrude_length)
    )

    return result

final_result = create_cad()

cq.exporters.export(final_result, "experiments/claude_agnostic_kshot_sonnet_detailed/generation_20260222_232533/generated_models/00998283/gpt_generated.stl")