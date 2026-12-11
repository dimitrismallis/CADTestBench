
import cadquery as cq

import sys, os
import math
import numpy as np
import cadquery as cq

def create_cad()-> cq.Workplane:
    # --- Parameters (mm) ---
    height = 40.0          # trapezoid height in Y
    bottom_w = 80.0        # bottom width in X
    top_w = 50.0           # top width in X
    thickness = 12.0       # extrusion in Z

    # Hole is a smaller, similar trapezoid
    hole_scale = 0.70      # "a little smaller" than outer
    hole_bottom_w = bottom_w * hole_scale
    hole_top_w = top_w * hole_scale
    hole_height = height * hole_scale

    # --- Helper: trapezoid wire centered at origin on XY plane ---
    def trapezoid_wire(w_bottom, w_top, h):
        # Define points CCW, centered about origin
        yb = -h / 2.0
        yt =  h / 2.0
        pts = [
            (-w_bottom / 2.0, yb),
            ( w_bottom / 2.0, yb),
            ( w_top    / 2.0, yt),
            (-w_top    / 2.0, yt),
        ]
        return cq.Workplane("XY").polyline(pts).close()

    # --- Outer solid ---
    outer = trapezoid_wire(bottom_w, top_w, height).extrude(thickness)

    # --- Inner trapezoidal through-hole (cut) ---
    result = (
        outer
        .faces(">Z").workplane()
        .center(0, 0)
        .polyline([
            (-hole_bottom_w / 2.0, -hole_height / 2.0),
            ( hole_bottom_w / 2.0, -hole_height / 2.0),
            ( hole_top_w    / 2.0,  hole_height / 2.0),
            (-hole_top_w    / 2.0,  hole_height / 2.0),
        ])
        .close()
        .cutThruAll()
    )

    return result

final_result = create_cad()

cq.exporters.export(final_result, "experiments/gpt52_agnostic_kshot/generation_20260217_120224/generated_models/00985482/gpt_generated.stl")