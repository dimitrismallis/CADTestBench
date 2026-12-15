
import cadquery as cq

import sys, os
import math
import numpy as np
import cadquery as cq

def create_cad() -> cq.Workplane:
    # Parameters
    square_size = 100.0
    extrude_height = 5.0

    # The square is centered at origin by default, so corners are at ±50, ±50
    half = square_size / 2.0

    # Triangle cutout from bottom-right corner
    # Bottom-right corner of the square is at (half, -half)
    # We want a right triangle whose right-angle corner aligns with the square's bottom-right corner.
    # Triangle vertices (in 2D, on the XY plane):
    #   - Right-angle corner: bottom-right of square (half, -half)
    #   - Along the bottom edge going left: (half - triangle_leg, -half)
    #   - Along the right edge going up:   (half, -half + triangle_leg)
    triangle_leg = 60.0  # size of the triangle legs

    # Create the square base
    square = cq.Workplane("XY").rect(square_size, square_size)

    # Create the triangle as a 2D wire using lineTo/close, then extrude
    # Triangle points:
    p1 = (half, -half)                        # right-angle corner (bottom-right)
    p2 = (half - triangle_leg, -half)         # along bottom edge
    p3 = (half, -half + triangle_leg)         # along right edge

    triangle_cut = (
        cq.Workplane("XY")
        .moveTo(p1[0], p1[1])
        .lineTo(p2[0], p2[1])
        .lineTo(p3[0], p3[1])
        .close()
        .extrude(extrude_height)
    )

    # Extrude the square and subtract the triangle
    result = (
        cq.Workplane("XY")
        .rect(square_size, square_size)
        .extrude(extrude_height)
        .cut(triangle_cut)
    )

    return result

final_result = create_cad()

cq.exporters.export(final_result, "experiments/claude_agnostic_skilled_sonnet_abstract/generation_20260224_112729/generated_models/00673788/gpt_generated.stl")