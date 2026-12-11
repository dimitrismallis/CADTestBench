
import cadquery as cq

import sys, os
import math
import numpy as np
import cadquery as cq

def create_cad() -> cq.Workplane:
    # --- Parameters ---
    rect_width = 80.0    # longer edge (horizontal)
    rect_height = 50.0   # shorter edge (vertical)
    tri_height = 30.0    # height of the isosceles triangle on top
    cutout_size = 10.0   # size of the triangular cutouts at bottom corners
    extrude_depth = 5.0  # extrusion thickness

    # --- Define the pentagon-like profile as a closed wire ---
    # The rectangle spans from (-rect_width/2, 0) to (rect_width/2, rect_height)
    # The triangle sits on top, apex at (0, rect_height + tri_height)
    # Bottom corners have small 45-degree triangular cutouts

    hw = rect_width / 2   # half-width
    c  = cutout_size       # shorthand

    # Vertices going counter-clockwise from bottom-left corner cutout:
    #
    #  Bottom-left corner cutout: instead of a sharp corner at (-hw, 0),
    #  we cut a right-isosceles triangle of leg = c:
    #    point A: (-hw + c,  0)   — along bottom edge
    #    point B: (-hw,      c)   — along left edge
    #
    #  Bottom-right corner cutout: instead of sharp corner at (hw, 0):
    #    point C: ( hw - c,  0)   — along bottom edge
    #    point D: ( hw,      c)   — along right edge
    #
    #  Then up the right side to top-right, across to triangle apex, back to top-left,
    #  down the left side to point B, across the bottom to point A.

    pts = [
        (-hw + c,  0),               # A  — bottom-left cutout, bottom point
        ( hw - c,  0),               # C  — bottom-right cutout, bottom point
        ( hw,      c),               # D  — bottom-right cutout, right point
        ( hw,      rect_height),     # top-right corner of rectangle
        ( 0,       rect_height + tri_height),  # apex of triangle
        (-hw,      rect_height),     # top-left corner of rectangle
        (-hw,      c),               # B  — bottom-left cutout, left point
    ]

    # Build the profile using the Sketch API then extrude
    # We'll use the Fluent API with moveTo / lineTo / close

    result = (
        cq.Workplane("XY")
        .moveTo(pts[0][0], pts[0][1])
        .lineTo(pts[1][0], pts[1][1])
        .lineTo(pts[2][0], pts[2][1])
        .lineTo(pts[3][0], pts[3][1])
        .lineTo(pts[4][0], pts[4][1])
        .lineTo(pts[5][0], pts[5][1])
        .lineTo(pts[6][0], pts[6][1])
        .close()
        .extrude(extrude_depth)
    )

    return result

final_result = create_cad()

cq.exporters.export(final_result, "experiments/claude_agnostic_skilled_sonnet_abstract/generation_20260224_112729/generated_models/00997616/gpt_generated.stl")