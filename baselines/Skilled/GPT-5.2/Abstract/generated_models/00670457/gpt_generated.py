
import cadquery as cq

import sys, os
import math
import numpy as np
import cadquery as cq

def create_cad()-> cq.Workplane:
    # --- Parameters ---
    rect_len = 120.0   # long dimension (X)
    rect_w   = 30.0    # short dimension (Y) -> must match trapezium base
    trap_top = 16.0    # top width of trapezium (along Y)
    trap_h   = 25.0    # trapezium height (along X, extending from rectangle short edge)
    thickness = 12.0   # extrusion height (Z)

    # --- 2D profile on XY ---
    # Rectangle centered at origin, long in X.
    # Trapezium is attached to the +X short edge of the rectangle.
    x_right = rect_len / 2.0
    x_trap_tip = x_right + trap_h

    profile = (
        cq.Workplane("XY")
        # Rectangle
        .rect(rect_len, rect_w)
        # Trapezium (isosceles), base coincident with rectangle's +X edge
        .moveTo(x_right, -rect_w / 2.0)                 # bottom of base
        .lineTo(x_right,  rect_w / 2.0)                 # top of base (base length = rect_w)
        .lineTo(x_trap_tip,  trap_top / 2.0)            # top-right corner
        .lineTo(x_trap_tip, -trap_top / 2.0)            # bottom-right corner
        .close()
        # Make a single face from the combined wires
        .combine()
    )

    # --- Extrude ---
    final_result = profile.extrude(thickness)

    return final_result

final_result = create_cad()

cq.exporters.export(final_result, "experiments/gpt52_agnostic_skilled/generation_20260217_113152/generated_models/00670457/gpt_generated.stl")