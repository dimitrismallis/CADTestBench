
import cadquery as cq

import sys, os
import math
import numpy as np
import cadquery as cq

def create_cad() -> cq.Workplane:
    # Create the large square box
    # Box centered at origin by default, so it spans from -0.75 to 0.75 in X and Y
    box = (
        cq.Workplane("XY")
        .box(1.5, 1.5, 0.09375)
    )

    # The box is centered, so corners are at:
    # Bottom-right corner: (0.75, -0.75) in XY
    # Bottom edge along X: from -0.75 to 0.75 (y = -0.75)
    # Right edge along Y: from -0.75 to 0.75 (x = 0.75)

    # Triangle right angle at bottom-right corner (0.75, -0.75)
    # One side along bottom edge (y = -0.75) measuring 1.125 units leftward:
    #   from (0.75, -0.75) to (0.75 - 1.125, -0.75) = (-0.375, -0.75)
    # Other side along right edge (x = 0.75) measuring 1.3125 units upward:
    #   from (0.75, -0.75) to (0.75, -0.75 + 1.3125) = (0.75, 0.5625)

    # Triangle vertices:
    # A = (0.75, -0.75)   <- right angle corner (bottom-right)
    # B = (-0.375, -0.75) <- along bottom edge
    # C = (0.75, 0.5625)  <- along right edge

    # Create the triangle as a 2D polygon and extrude it to cut through the box
    triangle_cut = (
        cq.Workplane("XY")
        .workplane(offset=-0.09375 / 2)  # start from bottom of box
        .polyline([
            (0.75, -0.75),
            (-0.375, -0.75),
            (0.75, 0.5625),
            (0.75, -0.75)
        ])
        .close()
        .extrude(0.09375)
    )

    # Subtract the triangle from the box
    result = box.cut(triangle_cut)

    return result

final_result = create_cad()

cq.exporters.export(final_result, "experiments/claude_agnostic_kshot_sonnet_detailed/generation_20260222_232533/generated_models/00673788/gpt_generated.stl")