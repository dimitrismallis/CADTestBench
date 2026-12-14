
import cadquery as cq

import sys, os
import math
import numpy as np
import cadquery as cq

def create_cad() -> cq.Workplane:
    # --- Parameters ---
    bottom_width = 80.0   # length of the bottom edge
    top_width    = 50.0   # length of the top edge
    base_angle   = 70.0   # base angle in degrees
    thickness    = 5.0    # extrusion thickness

    # Compute the height of the trapezoid from the base angle
    # The horizontal offset on each side = (bottom_width - top_width) / 2
    half_diff = (bottom_width - top_width) / 2.0
    height = half_diff * math.tan(math.radians(base_angle))

    # Define the four corners of the isosceles trapezoid, centered at origin
    # Bottom edge centered on X axis, top edge centered on X axis
    half_bottom = bottom_width / 2.0
    half_top    = top_width    / 2.0

    # Vertices (counter-clockwise):
    #   bottom-left, bottom-right, top-right, top-left
    pts = [
        (-half_bottom, 0.0),
        ( half_bottom, 0.0),
        ( half_top,    height),
        (-half_top,    height),
    ]

    # Build the sketch using the Fluent API with lineTo / close
    result = (
        cq.Workplane("XY")
        .moveTo(pts[0][0], pts[0][1])
        .lineTo(pts[1][0], pts[1][1])
        .lineTo(pts[2][0], pts[2][1])
        .lineTo(pts[3][0], pts[3][1])
        .close()
        .extrude(thickness)
    )

    return result

final_result = create_cad()

cq.exporters.export(final_result, "experiments/claude_agnostic_skilled_sonnet_abstract/generation_20260224_112729/generated_models/00999141/gpt_generated.stl")