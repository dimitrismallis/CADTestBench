
import cadquery as cq

import sys, os
import math
import numpy as np
import cadquery as cq

def create_cad() -> cq.Workplane:
    # --- Parameters ---
    bottom_width = 80.0   # width of the longer parallel side
    top_width    = 40.0   # width of the shorter parallel side
    height_2d    = 50.0   # height of the trapezium (perpendicular distance between parallel sides)
    depth        = 30.0   # extrusion depth (thickness of the prism)

    # --- Derived values ---
    # A regular (isosceles) trapezoid is symmetric about the Y-axis.
    # Bottom edge runs from (-bottom_width/2, 0) to (bottom_width/2, 0)
    # Top edge runs from (-top_width/2, height_2d) to (top_width/2, height_2d)
    bw = bottom_width / 2.0
    tw = top_width   / 2.0
    h  = height_2d

    # Define the four vertices of the isosceles trapezoid (in 2D, XY plane)
    # Going counter-clockwise:
    #   bottom-left  → bottom-right → top-right → top-left
    pts = [
        (-bw,  0),   # bottom-left
        ( bw,  0),   # bottom-right
        ( tw,  h),   # top-right
        (-tw,  h),   # top-left
    ]

    # --- Build the sketch and extrude ---
    result = (
        cq.Workplane("XY")
        .moveTo(pts[0][0], pts[0][1])
        .lineTo(pts[1][0], pts[1][1])
        .lineTo(pts[2][0], pts[2][1])
        .lineTo(pts[3][0], pts[3][1])
        .close()
        .extrude(depth)
    )

    return result

final_result = create_cad()

cq.exporters.export(final_result, "experiments/claude_agnostic_skilled_sonnet_abstract/generation_20260224_112729/generated_models/00985494/gpt_generated.stl")