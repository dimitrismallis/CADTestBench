
import cadquery as cq

import sys, os
import math
import numpy as np
import cadquery as cq

def create_cad() -> cq.Workplane:
    # --- Parameters ---
    rect_length = 0.525   # X dimension
    rect_width  = 0.75    # Y dimension (extrusion depth)
    rect_height = 0.1125  # Z dimension

    trap_long_base  = rect_length   # 0.525 - bottom of trapezoid (matches rectangle length)
    trap_short_base = 0.3           # top of trapezoid (smaller base)
    trap_height     = rect_height   # 0.1125 - same as rectangle height

    # The trapezoid sits on top of the rectangle.
    # Rectangle occupies Z from -rect_height/2 to +rect_height/2 (centered).
    # We want the trapezoid's shorter base attached to the top of the rectangle,
    # so the trapezoid extends upward from rect_height/2 to rect_height/2 + trap_height.

    # Build the combined 2D profile in the XZ plane (to be extruded along Y).
    # Rectangle corners (centered at origin in X, centered in Z):
    #   Bottom-left:  (-rect_length/2,  -rect_height/2)
    #   Bottom-right: ( rect_length/2,  -rect_height/2)
    #   Top-right:    ( rect_length/2,   rect_height/2)
    #   Top-left:     (-rect_length/2,   rect_height/2)

    # Trapezoid (isosceles) sits on top of rectangle:
    #   The longer base aligns with the top edge of the rectangle:
    #     Left:  (-trap_long_base/2,  rect_height/2)
    #     Right: ( trap_long_base/2,  rect_height/2)
    #   The shorter base is at the top of the trapezoid:
    #     Left:  (-trap_short_base/2, rect_height/2 + trap_height)
    #     Right: ( trap_short_base/2, rect_height/2 + trap_height)

    # Combined profile vertices (going around counter-clockwise):
    rl = rect_length / 2
    rh_bot = -rect_height / 2
    rh_top =  rect_height / 2
    tl = trap_long_base / 2
    ts = trap_short_base / 2
    th_top = rect_height / 2 + trap_height

    # Profile points in XZ plane (x, z):
    pts = [
        (-rl,  rh_bot),   # 0: rect bottom-left
        ( rl,  rh_bot),   # 1: rect bottom-right
        ( rl,  rh_top),   # 2: rect top-right  (= trap long base right)
        ( ts,  th_top),   # 3: trap short base right
        (-ts,  th_top),   # 4: trap short base left
        (-rl,  rh_top),   # 5: rect top-left   (= trap long base left)
    ]

    # Build the profile using the XZ workplane (normal = Y axis),
    # then extrude along Y by rect_width.
    # We draw the closed polygon in the XZ plane.

    profile = (
        cq.Workplane("XZ")
        .moveTo(pts[0][0], pts[0][1])
        .lineTo(pts[1][0], pts[1][1])
        .lineTo(pts[2][0], pts[2][1])
        .lineTo(pts[3][0], pts[3][1])
        .lineTo(pts[4][0], pts[4][1])
        .lineTo(pts[5][0], pts[5][1])
        .close()
        .extrude(rect_width)
    )

    # Center the result along Y (extrude goes in +Y by default, so shift by -rect_width/2)
    final_result = profile.

cq.exporters.export(final_result, "experiments/claude_agnostic_skilled_sonnet_detailed/generation_20260222_232431/generated_models/00681760/gpt_generated.stl")