
import cadquery as cq

import sys, os
import math
import numpy as np
import cadquery as cq

def create_cad() -> cq.Workplane:
    # Dimensions
    sq_size = 1.5
    height = 0.09375

    # Triangle dimensions (cut from bottom-right corner)
    tri_base = 1.125    # along bottom edge (X direction)
    tri_height = 1.3125  # along right edge (Y direction)

    # Create the base square, centered at origin on XY plane
    # Square spans from -0.75 to 0.75 in X and Y
    base = cq.Workplane("XY").rect(sq_size, sq_size).extrude(height)

    # The square is centered at origin:
    # X: -0.75 to +0.75
    # Y: -0.75 to +0.75
    # Bottom-right corner is at (+0.75, -0.75)

    # Triangle vertices for the cut:
    # - Right angle at bottom-right corner: (0.75, -0.75)
    # - One side along bottom edge (going left): (0.75 - 1.125, -0.75) = (-0.375, -0.75)
    # - Other side along right edge (going up): (0.75, -0.75 + 1.3125) = (0.75, 0.5625)

    br_x = 0.75
    br_y = -0.75

    p1 = (br_x, br_y)                        # bottom-right corner (right angle)
    p2 = (br_x - tri_base, br_y)             # along bottom edge to the left
    p3 = (br_x, br_y + tri_height)           # along right edge upward

    # Create the triangular cut as an extruded solid
    triangle_cut = (
        cq.Workplane("XY")
        .moveTo(p1[0], p1[1])
        .lineTo(p2[0], p2[1])
        .lineTo(p3[0], p3[1])
        .close()
        .extrude(height)
    )

    # Subtract the triangle from the base square
    final_result = base.cut(triangle_cut)

    return final_result

final_result = create_cad()

cq.exporters.export(final_result, "experiments/claude_agnostic_skilled_sonnet_detailed/generation_20260222_232431/generated_models/00673788/gpt_generated.stl")