
import cadquery as cq

import sys, os
import math
import numpy as np
import cadquery as cq

def create_cad()-> cq.Workplane:
    # --- Parameters ---
    rect_L = 80.0   # longer side
    rect_W = 40.0   # smaller side ~ half of longer side

    trap_h = rect_W          # trapezoid height matches rectangle width for a clean join
    trap_base_long = rect_W  # longer base equals rectangle width (so it can connect to the rectangle end)
    trap_base_short = rect_W * 0.55  # shorter base
    trap_len = 35.0          # length of trapezoid along the rectangle's long axis

    thickness = 20.0         # extrusion height

    # --- 2D profile: rectangle + right trapezoid attached to one end ---
    # Place rectangle from x=0..rect_L, y=-rect_W/2..+rect_W/2
    # Attach trapezoid to the rectangle's +X end (x=rect_L), extending to +X.
    y0 = -rect_W / 2.0
    y1 = rect_W / 2.0

    # Trapezoid: longer base at x=rect_L (length = trap_base_long),
    # shorter base at x=rect_L+trap_len (length = trap_base_short),
    # aligned to bottom edge to make it a "right" trapezoid (one non-parallel side vertical in Y).
    trap_y0 = y0
    trap_y1 = y0 + trap_base_long
    trap_y2 = y0 + trap_base_short

    profile = (
        cq.Workplane("XY")
        .moveTo(0, y0)
        .lineTo(rect_L, y0)                 # rectangle bottom
        .lineTo(rect_L, trap_y0)            # same point (explicit for clarity)
        .lineTo(rect_L, trap_y1)            # up along long base (at rectangle end)
        .lineTo(rect_L + trap_len, trap_y2) # slanted side to short base
        .lineTo(rect_L + trap_len, trap_y0) # down (right side)
        .lineTo(rect_L, trap_y0)            # back to join point
        .lineTo(rect_L, y1)                 # rectangle right edge up to top
        .lineTo(0, y1)                      # rectangle top
        .close()
    )

    # --- Extrude to 3D ---
    final_result = profile.extrude(thickness)

    return final_result

final_result = create_cad()

cq.exporters.export(final_result, "experiments/gpt52_agnostic_skilled/generation_20260217_113152/generated_models/00675498/gpt_generated.stl")