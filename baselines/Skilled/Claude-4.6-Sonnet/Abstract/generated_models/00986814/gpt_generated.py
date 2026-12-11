
import cadquery as cq

import sys, os
import math
import numpy as np
import cadquery as cq

def create_cad() -> cq.Workplane:
    # --- Parameters ---
    rect_length = 80.0
    rect_width  = 20.0
    rect_height = 5.0   # extrusion height for the rectangle base

    cyl_radius  = 3.0
    cyl_height  = rect_height  # same extrusion height as the rectangle
    cyl_spacing = 10.0         # center-to-center distance between the two cylinders

    # --- Base Rectangle ---
    # Create a long rectangle centered at the origin and extrude it upward
    base = (
        cq.Workplane("XY")
        .rect(rect_length, rect_width)
        .extrude(rect_height)
    )

    # --- Two Small Cylinders on One End ---
    # Place the cylinders near one end of the rectangle (the +X end).
    # The rectangle spans from -rect_length/2 to +rect_length/2 in X.
    # We position the cylinders close to the +X end, centered in Y.
    cyl_x = rect_length / 2 - cyl_radius * 2   # inset slightly from the +X edge
    cyl_y_left  =  cyl_spacing / 2
    cyl_y_right = -cyl_spacing / 2

    cylinders = (
        cq.Workplane("XY")
        # Draw the first circle
        .moveTo(cyl_x, cyl_y_left)
        .circle(cyl_radius)
        # Draw the second circle
        .moveTo(cyl_x, cyl_y_right)
        .circle(cyl_radius)
        # Extrude both circles by the same height as the rectangle
        .extrude(cyl_height)
    )

    # --- Combine base and cylinders ---
    final_result = base.union(cylinders)

    return final_result

final_result = create_cad()

cq.exporters.export(final_result, "experiments/claude_agnostic_skilled_sonnet_abstract/generation_20260224_112729/generated_models/00986814/gpt_generated.stl")