
import cadquery as cq

import sys, os
import math
import numpy as np
import cadquery as cq

def create_cad()-> cq.Workplane:
    # --- Parameters (mm) ---
    rect_len = 120.0   # long dimension of rectangle (X)
    rect_w   = 30.0    # short dimension of rectangle (Y) -> matches trapezium base
    trap_h   = 25.0    # trapezium height (extends in +X from rectangle end)
    trap_top = 16.0    # trapezium top length (parallel to base, centered)

    # Build a single 2D profile on XY:
    # Rectangle spans x=[0, rect_len], y=[-rect_w/2, +rect_w/2]
    # Trapezium attaches to rectangle's short edge at x=rect_len, with base length = rect_w
    yb = rect_w / 2.0
    yt = trap_top / 2.0

    profile = (
        cq.Workplane("XY")
        .polyline([
            (0.0, -yb),                 # rectangle bottom-left
            (rect_len, -yb),            # rectangle bottom-right (attachment corner)
            (rect_len + trap_h, -yt),   # trapezium bottom-right (slanted side)
            (rect_len + trap_h,  yt),   # trapezium top-right
            (rect_len,  yb),            # trapezium top-left (attachment corner)
            (0.0,  yb),                 # rectangle top-left
        ])
        .close()
    )

    # Extrude the combined profile
    thickness = 20.0
    final_result = profile.extrude(thickness)

    return final_result

final_result = create_cad()

cq.exporters.export(final_result, "experiments/gpt52_agnostic_kshot/generation_20260217_120224/generated_models/00670457/gpt_generated.stl")