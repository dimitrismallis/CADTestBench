
import cadquery as cq

import sys, os
import math
import numpy as np
import cadquery as cq

def create_cad() -> cq.Workplane:
    # --- Parameters ---
    rect_length = 0.25
    rect_width  = 0.75
    rect_height = 0.02

    cyl_diameter = 0.07
    cyl_radius   = cyl_diameter / 2
    cyl_height   = 0.04

    # --- Base Rectangle ---
    base = (
        cq.Workplane("XY")
        .rect(rect_length, rect_width)
        .extrude(rect_height)
    )

    # Place the two cylinders on one end (near the +Y edge of the rectangle)
    # The rectangle spans from -rect_width/2 to +rect_width/2 in Y
    # and from -rect_length/2 to +rect_length/2 in X.
    # We place the cylinders near the +Y end, side by side along X.

    # Y position: near the +Y edge, offset inward by one radius
    cyl_y = rect_width / 2 - cyl_radius - 0.005

    # X positions: two cylinders side by side, centered on X=0
    spacing = cyl_diameter + 0.01  # small gap between cylinders
    cyl_x1 = -spacing / 2
    cyl_x2 =  spacing / 2

    # --- Two Cylinders on top of the base ---
    result = (
        base
        .faces(">Z")
        .workplane()
        .pushPoints([(cyl_x1, cyl_y), (cyl_x2, cyl_y)])
        .circle(cyl_radius)
        .extrude(cyl_height)
    )

    return result

final_result = create_cad()

cq.exporters.export(final_result, "experiments/claude_agnostic_skilled_sonnet_detailed/generation_20260222_232431/generated_models/00986814/gpt_generated.stl")