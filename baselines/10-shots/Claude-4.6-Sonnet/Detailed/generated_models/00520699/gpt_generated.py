
import cadquery as cq

import sys, os
import math
import numpy as np
import cadquery as cq

def create_cad() -> cq.Workplane:
    # Create the bulb (small cylinder) at the base
    bulb = (
        cq.Workplane("XY")
        .circle(0.075)  # radius = diameter/2 = 0.15/2
        .extrude(0.0375)
    )

    # Create the stem (long rectangle) positioned at the top edge of the circle
    # The rectangle extends from the circle upward
    # Width of rectangle: 0.093715, Length: 0.691425, Height: 0.02625
    # Position it so it starts at the edge of the circle and extends upward
    # The rectangle should be centered on X, starting from the top of the bulb

    # The stem is positioned so it extends from the circle
    # Center the rectangle in X, offset in Y so one end aligns with circle edge
    # Rectangle half-width = 0.093715/2 = 0.0468575
    # Circle radius = 0.075
    # Position stem so it starts near the circle center and extends outward

    stem_length = 0.691425
    stem_width = 0.093715
    stem_height = 0.02625

    # Position the stem: centered in X (within the circle diameter),
    # extending from center of circle upward along Y axis
    # The stem starts at y=0 (circle center) and extends to y=stem_length
    stem = (
        cq.Workplane("XY")
        .workplane(offset=0)
        .center(0, stem_length / 2)
        .box(stem_width, stem_length, stem_height, centered=True)
        .translate((0, 0, stem_height / 2))
    )

    # Combine bulb and stem
    result = bulb.union(stem)

    # Rotate the entire assembly 90 degrees around X axis for proper orientation
    # This makes the thermometer stand vertically (along Z axis)
    result = result.rotate((0, 0, 0), (1, 0, 0), -90)

    return result

final_result = create_cad()

cq.exporters.export(final_result, "experiments/claude_agnostic_kshot_sonnet_detailed/generation_20260222_232533/generated_models/00520699/gpt_generated.stl")