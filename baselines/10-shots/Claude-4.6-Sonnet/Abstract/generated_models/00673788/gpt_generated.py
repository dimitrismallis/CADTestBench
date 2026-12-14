
import cadquery as cq

import sys, os
import math
import numpy as np
import cadquery as cq

def create_cad() -> cq.Workplane:
    # Square dimensions
    side = 100.0
    extrude_height = 5.0

    # Triangle leg lengths (cut from bottom-right corner)
    tri_leg = 60.0  # legs of the right triangle

    # The square is centered at origin by default in CadQuery
    # So corners are at (±50, ±50)
    # Bottom-right corner is at (+50, -50)

    half = side / 2.0

    # Define the square profile as a closed polygon
    # Then subtract a right triangle from the bottom-right corner

    # Square vertices (counter-clockwise):
    # top-left, top-right, bottom-right, bottom-left
    sq_pts = [
        (-half,  half),
        ( half,  half),
        ( half, -half),
        (-half, -half),
    ]

    # Right triangle vertices at bottom-right corner:
    # The right angle is at the bottom-right corner (half, -half)
    # One leg goes up along the right edge, one leg goes left along the bottom edge
    tri_pts = [
        (half,        -half),           # right angle corner (bottom-right)
        (half,        -half + tri_leg), # up along right edge
        (half - tri_leg, -half),        # left along bottom edge
    ]

    # Build the square face
    square = (
        cq.Workplane("XY")
        .moveTo(sq_pts[0][0], sq_pts[0][1])
        .lineTo(sq_pts[1][0], sq_pts[1][1])
        .lineTo(sq_pts[2][0], sq_pts[2][1])
        .lineTo(sq_pts[3][0], sq_pts[3][1])
        .close()
        .extrude(extrude_height)
    )

    # Build the triangle cutter (extruded tall enough to cut through)
    triangle_cut = (
        cq.Workplane("XY")
        .moveTo(tri_pts[0][0], tri_pts[0][1])
        .lineTo(tri_pts[1][0], tri_pts[1][1])
        .lineTo(tri_pts[2][0], tri_pts[2][1])
        .close()
        .extrude(extrude_height)
    )

    # Subtract the triangle from the square
    result = square.cut(triangle_cut)

    return result

final_result = create_cad()

cq.exporters.export(final_result, "experiments/claude_agnostic_kshot_sonnet/generation_20260221_165625/generated_models/00673788/gpt_generated.stl")