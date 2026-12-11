
import cadquery as cq

import sys, os
import math
import numpy as np
import cadquery as cq

def create_cad() -> cq.Workplane:
    # Main cylinder: diameter 1.5, height 0.375
    radius = 1.5 / 2
    height = 0.375

    # Create the main cylinder
    result = (
        cq.Workplane("XY")
        .circle(radius)
        .extrude(height)
    )

    # Add central hole: diameter 0.1875
    result = (
        result
        .faces(">Z").workplane()
        .hole(0.1875)
    )

    # Add three smaller holes arranged in a triangular formation
    # Each hole has diameter 0.1125, offset from center by 0.24375
    small_hole_diameter = 0.1125
    offset = 0.24375

    # Three holes at 120 degree intervals (triangular formation)
    # Starting at 90 degrees (top of triangle)
    angles = [90, 210, 330]

    for angle in angles:
        angle_rad = math.radians(angle)
        x = offset * math.cos(angle_rad)
        y = offset * math.sin(angle_rad)
        result = (
            result
            .faces(">Z").workplane()
            .center(x, y)
            .hole(small_hole_diameter)
        )

    return result

final_result = create_cad()

cq.exporters.export(final_result, "experiments/claude_agnostic_kshot_sonnet_detailed/generation_20260222_232533/generated_models/00997300/gpt_generated.stl")