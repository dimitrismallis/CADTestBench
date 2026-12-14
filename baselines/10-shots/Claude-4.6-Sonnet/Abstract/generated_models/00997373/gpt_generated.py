
import cadquery as cq

import sys, os
import math
import numpy as np
import cadquery as cq

def create_cad() -> cq.Workplane:
    # Rectangle dimensions
    length = 100  # mm (longer side)
    width = 40    # mm (shorter side)
    height = 8    # mm (small extrusion)

    # Hole parameters
    hole_diameter = 6   # mm
    hole_radius = hole_diameter / 2

    # Number of holes aligned with the shorter side (width direction)
    num_holes = 3

    # Holes positioned towards one end of the rectangle (along the length)
    # Place holes near the left end (negative X side)
    hole_x_offset = -length / 2 + 15  # offset from left edge

    # Distribute holes evenly along the width (Y axis)
    spacing = width / (num_holes + 1)
    hole_positions = [
        (hole_x_offset, -width / 2 + spacing * (i + 1))
        for i in range(num_holes)
    ]

    # Create the base rectangular box
    result = (
        cq.Workplane("XY")
        .box(length, width, height)
    )

    # Add through-holes aligned with the shorter side, towards one end
    for (x, y) in hole_positions:
        result = (
            result
            .faces(">Z")
            .workplane()
            .center(x, y)
            .hole(hole_diameter)
        )

    return result

final_result = create_cad()

cq.exporters.export(final_result, "experiments/claude_agnostic_kshot_sonnet/generation_20260221_165625/generated_models/00997373/gpt_generated.stl")