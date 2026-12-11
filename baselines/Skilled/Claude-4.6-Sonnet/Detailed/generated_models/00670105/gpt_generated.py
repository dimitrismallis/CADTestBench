
import cadquery as cq

import sys, os
import math
import numpy as np
import cadquery as cq

def create_cad() -> cq.Workplane:
    # --- Parameters ---
    rect_height = 0.2727275   # height of the rectangular lower part
    rect_length = 0.477273    # length (width) of the rectangular lower part
    tri_base    = 0.204545    # base length of the triangular top part
    extrude_width = 0.75      # extrusion depth (width of the prism)

    # --- Derived values ---
    # The rectangle is centered on X, so it spans from -rect_length/2 to +rect_length/2
    half_rect = rect_length / 2.0

    # The triangle sits on top of the rectangle.
    # Its base is centered, so it spans from -tri_base/2 to +tri_base/2
    half_tri = tri_base / 2.0

    # The apex of the triangle is at the center X, at the top of the rectangle
    # We need to determine the triangle height. For a proper pentagon-like shape,
    # we'll compute the triangle height so the slanted sides connect the rectangle
    # corners to the triangle base corners, then meet at the apex.
    # The triangle base corners are at x = ±half_tri, y = rect_height
    # The rectangle top corners are at x = ±half_rect, y = rect_height
    # The apex is at x = 0, y = rect_height + tri_height
    # For a symmetric shape, we choose the triangle height proportionally.
    # Using the ratio of the triangle base to rectangle length:
    tri_height = (tri_base / rect_length) * rect_height

    # --- Pentagon profile vertices (counter-clockwise) ---
    # Bottom-left corner of rectangle
    p1 = (-half_rect, 0.0)
    # Bottom-right corner of rectangle
    p2 = ( half_rect, 0.0)
    # Top-right corner of rectangle (also right base of triangle region)
    p3 = ( half_rect, rect_height)
    # Right base corner of triangle
    p4 = ( half_tri,  rect_height)
    # Apex of triangle
    p5 = ( 0.0,       rect_height + tri_height)
    # Left base corner of triangle
    p6 = (-half_tri,  rect_height)
    # Top-left corner of rectangle (also left base of triangle region)
    p7 = (-half_rect, rect_height)

    # The pentagon has 5 vertices:
    # Bottom-left, Bottom-right, Top-right, Apex, Top-left
    # But we need to include the triangle base transition points for accuracy.
    # A true pentagon here: bottom-left, bottom-right, right shoulder, apex, left shoulder
    # We'll use all 7 points to accurately represent the shape described.

    # Build the 2D profile using a closed wire
    pentagon_profile = (
        cq.Workplane("XY")
        .moveTo(p1[0], p1[1])
        .lineTo(p2[0], p2[1])
        .lineTo(p3[0], p3[1])
        .lineTo(p4[0], p4[1])
        .lineTo(p5[0], p5[1])
        .lineTo(p6[0], p6[1])
        .lineTo(p7[0], p7[1])
        .close()
    )

    # --- Extrude along Z axis ---
    final_result = pentagon_profile.extrude(extrude_width)

    return final_result

final_result = create_cad()

cq.exporters.export(final_result, "experiments/claude_agnostic_skilled_sonnet_detailed/generation_20260222_232431/generated_models/00670105/gpt_generated.stl")