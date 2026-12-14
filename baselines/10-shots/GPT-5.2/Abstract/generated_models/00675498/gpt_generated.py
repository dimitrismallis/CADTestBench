
import cadquery as cq

import sys, os
import math
import numpy as np
import cadquery as cq

def create_cad()-> cq.Workplane:
    # --- Parameters (mm) ---
    # Rectangle: smaller side ~ half of larger side
    rect_L = 80.0   # larger side (X direction)
    rect_W = 40.0   # smaller side (Y direction) ~ half of rect_L

    # Right trapezoid attached to the +X end of the rectangle
    trap_h = rect_W         # height in Y (so it matches rectangle width)
    trap_base_long = rect_W # longer base (in Y) - will be connected to rectangle end
    trap_base_short = rect_W * 0.55
    trap_len = 35.0         # length in X (how far the trapezoid extends)

    thickness = 20.0        # extrusion height in Z

    # --- Build 2D sketch on XY plane ---
    # Rectangle centered at origin
    rect = cq.Workplane("XY").rect(rect_L, rect_W)

    # Right trapezoid placed to the right of the rectangle, sharing the rectangle's +X edge.
    # Define trapezoid vertices in XY:
    # Left side (at x = rect_L/2) is the longer base (vertical segment in Y).
    x0 = rect_L / 2.0
    x1 = x0 + trap_len
    y_long = trap_base_long / 2.0
    y_short = trap_base_short / 2.0

    trap_pts = [
        (x0, -y_long),   # bottom-left (long base)
        (x0,  y_long),   # top-left
        (x1,  y_short),  # top-right (short base)
        (x1, -y_short),  # bottom-right
    ]

    trap = cq.Workplane("XY").polyline(trap_pts).close()

    # Combine into one profile and extrude
    final_result = rect.union(trap).extrude(thickness)

    return final_result

final_result = create_cad()

cq.exporters.export(final_result, "experiments/gpt52_agnostic_kshot/generation_20260217_120224/generated_models/00675498/gpt_generated.stl")