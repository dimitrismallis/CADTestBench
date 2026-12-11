
import cadquery as cq

import sys, os
import math
import numpy as np
import cadquery as cq

def create_cad() -> cq.Workplane:
    # --- Parameters ---
    # Trapezoid dimensions
    bottom_width = 60.0   # longer base
    top_width    = 30.0   # shorter base
    height       = 40.0   # height of the trapezoid cross-section
    length       = 200.0  # extrusion length (the "long" dimension)

    # --- Isosceles Trapezoid Sketch (on XY plane) ---
    # Vertices of the isosceles trapezoid, centered at origin:
    #   Bottom base centered on X axis at y = -height/2
    #   Top base centered on X axis at y = +height/2
    half_bottom = bottom_width / 2.0
    half_top    = top_width    / 2.0
    half_h      = height       / 2.0

    # Define the four corners (going counter-clockwise):
    #   bottom-left, bottom-right, top-right, top-left
    pts = [
        (-half_bottom, -half_h),   # bottom-left
        ( half_bottom, -half_h),   # bottom-right
        ( half_top,     half_h),   # top-right
        (-half_top,     half_h),   # top-left
    ]

    # Build the closed 2D wire using the Fluent API
    trapezoid = (
        cq.Workplane("XY")
        .moveTo(pts[0][0], pts[0][1])
        .lineTo(pts[1][0], pts[1][1])
        .lineTo(pts[2][0], pts[2][1])
        .lineTo(pts[3][0], pts[3][1])
        .close()
    )

    # --- Extrude along Z axis ---
    final_result = trapezoid.extrude(length)

    return final_result

final_result = create_cad()

cq.exporters.export(final_result, "experiments/claude_agnostic_skilled_sonnet_abstract/generation_20260224_112729/generated_models/00998283/gpt_generated.stl")