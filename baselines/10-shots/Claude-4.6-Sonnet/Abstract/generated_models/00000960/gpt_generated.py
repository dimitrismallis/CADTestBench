
import cadquery as cq

import sys, os
import math
import numpy as np
import cadquery as cq

def create_cad() -> cq.Workplane:
    # First rectangle dimensions
    width1 = 60
    height1 = 40
    thickness = 5

    # Second rectangle dimensions (smaller)
    width2 = 30
    height2 = 20  # half the height of the first

    # Create the first rectangle (box), centered at origin
    rect1 = cq.Workplane("XY").box(width1, height1, thickness)

    # The first rectangle spans:
    #   X: -30 to +30
    #   Y: -20 to +20
    #   Z: -2.5 to +2.5

    # The second rectangle should connect to the RIGHT edge of the first (x = +30)
    # and start halfway up (y = 0, i.e., the midpoint of the first rectangle's height)
    # So the second rectangle spans:
    #   X: +30 to +30+width2  => +30 to +60
    #   Y: 0 to +height2      => 0 to +20
    #   Z: same as first      => centered at 0

    # Position the second box:
    # Center X: 30 + width2/2 = 30 + 15 = 45
    # Center Y: 0 + height2/2 = 0 + 10 = 10
    # Center Z: 0

    rect2 = (
        cq.Workplane("XY")
        .center(width1 / 2 + width2 / 2, height2 / 2)
        .box(width2, height2, thickness)
    )

    # Combine both rectangles
    result = rect1.union(rect2)

    return result

final_result = create_cad()

cq.exporters.export(final_result, "experiments/claude_agnostic_kshot_sonnet/generation_20260221_165625/generated_models/00000960/gpt_generated.stl")