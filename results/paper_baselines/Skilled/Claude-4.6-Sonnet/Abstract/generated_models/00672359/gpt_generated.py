
import cadquery as cq

import sys, os
import math
import numpy as np
import cadquery as cq

def create_cad() -> cq.Workplane:
    # --- Parameters ---
    side = 20.0       # side length of the square (and the right-angle edges of the triangle)
    depth = 3.0       # extrusion depth (small amount)

    # --- Build the combined profile ---
    # The square occupies y = 0 to y = side, x = 0 to x = side.
    # The right-angle triangle sits on top of the square (at y = side).
    # Triangle vertices:
    #   Bottom-left  : (0, side)   — shared with top-left corner of square
    #   Bottom-right : (side, side) — shared with top-right corner of square
    #   Apex         : (side, side + side) — the right angle is at bottom-right,
    #                  so the two shorter (right-angle) legs are:
    #                    horizontal leg: (0, side) → (side, side)  length = side  ✓
    #                    vertical leg  : (side, side) → (side, side+side) length = side  ✓
    #                  The hypotenuse connects (0, side) to (side, 2*side).

    # Combined polygon vertices (counter-clockwise):
    #   (0, 0)            bottom-left of square
    #   (side, 0)         bottom-right of square
    #   (side, side)      top-right of square  = right-angle vertex of triangle
    #   (side, 2*side)    apex of triangle (top of vertical leg)
    #   (0, side)         top-left of square = start of hypotenuse / other triangle base corner

    pts = [
        (0,        0),
        (side,     0),
        (side,     side),
        (side,     2 * side),
        (0,        side),
    ]

    # Build the profile using the Fluent API:
    # moveTo the first point, draw lines to each subsequent point, then close.
    result = (
        cq.Workplane("XY")
        .moveTo(pts[0][0], pts[0][1])
        .lineTo(pts[1][0], pts[1][1])
        .lineTo(pts[2][0], pts[2][1])
        .lineTo(pts[3][0], pts[3][1])
        .lineTo(pts[4][0], pts[4][1])
        .close()
        .extrude(depth)
    )

    return result

final_result = create_cad()

cq.exporters.export(final_result, "experiments/claude_agnostic_skilled_sonnet_abstract/generation_20260224_112729/generated_models/00672359/gpt_generated.stl")