
import cadquery as cq

import sys, os
import math
import numpy as np
import cadquery as cq

def create_cad()-> cq.Workplane:
    # --- Parameters (units as given in prompt) ---
    rect_len = 0.75
    rect_wid = 0.664347

    trap_h = 0.374227
    trap_base_short = 0.280836
    trap_base_long = 0.562673  # this base attaches to the rectangle end

    extrude_depth = 0.664347

    # Build a single closed 2D profile: rectangle + right trapezoid appended on +X end
    # Rectangle corners (centered in Y about 0 for convenience), from x=0 to x=rect_len
    y0 = -rect_wid / 2.0
    y1 =  rect_wid / 2.0

    # Place trapezoid so its longer base lies on the rectangle's right edge at x=rect_len,
    # centered in Y. Trapezoid extends in +X direction by trap_h.
    trap_y0_long = -trap_base_long / 2.0
    trap_y1_long =  trap_base_long / 2.0
    trap_y0_short = -trap_base_short / 2.0
    trap_y1_short =  trap_base_short / 2.0

    x_rect_left = 0.0
    x_rect_right = rect_len
    x_trap_right = rect_len + trap_h

    # Polygon points in CCW order around the *outer boundary* of rectangle+trapezoid union
    pts = [
        (x_rect_left,  y0),                # rectangle bottom-left
        (x_rect_right, y0),                # rectangle bottom-right
        (x_rect_right, trap_y0_long),      # up along rectangle right edge to trapezoid base bottom
        (x_trap_right, trap_y0_short),     # trapezoid bottom-right
        (x_trap_right, trap_y1_short),     # trapezoid top-right
        (x_rect_right, trap_y1_long),      # trapezoid base top (on rectangle right edge)
        (x_rect_right, y1),                # up to rectangle top-right
        (x_rect_left,  y1),                # rectangle top-left
    ]

    final_result = (
        cq.Workplane("XY")
        .polyline(pts)
        .close()
        .extrude(extrude_depth)
    )

    return final_result

final_result = create_cad()

cq.exporters.export(final_result, "experiments/gpt_KSHOT/generation_20260228_165209/generated_models/00675498/gpt_generated.stl")