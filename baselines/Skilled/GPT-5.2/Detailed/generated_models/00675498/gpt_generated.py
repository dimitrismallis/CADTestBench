
import cadquery as cq

import sys, os
import math
import numpy as np
import cadquery as cq

def create_cad()-> cq.Workplane:
    # --- Parameters (units as given) ---
    rect_L = 0.75
    rect_W = 0.664347

    trap_h = 0.374227
    trap_base_short = 0.280836
    trap_base_long  = 0.562673

    depth = 0.664347

    # Build a single closed 2D profile:
    # Rectangle spans x=[0, rect_L], y=[-rect_W/2, +rect_W/2]
    # Right trapezoid attached to rectangle's +X end (x=rect_L),
    # with its longer base coincident with that end.
    y0 = -trap_base_long / 2.0
    y1 =  trap_base_long / 2.0
    y2 =  trap_base_short / 2.0
    y3 = -trap_base_short / 2.0

    profile = (
        cq.Workplane("XY")
        .moveTo(0, -rect_W/2)
        .lineTo(rect_L, -rect_W/2)
        # transition along the rectangle end to the trapezoid long base start
        .lineTo(rect_L, y0)
        # trapezoid: long base at x=rect_L, short base at x=rect_L+trap_h
        .lineTo(rect_L, y1)
        .lineTo(rect_L + trap_h, y2)
        .lineTo(rect_L + trap_h, y3)
        .lineTo(rect_L, y0)
        # back along rectangle perimeter
        .lineTo(rect_L, rect_W/2)
        .lineTo(0, rect_W/2)
        .close()
    )

    final_result = profile.extrude(depth)
    return final_result

final_result = create_cad()

cq.exporters.export(final_result, "experiments/gpt52_agnostic_skilled_detailed/generation_20260225_155710/generated_models/00675498/gpt_generated.stl")