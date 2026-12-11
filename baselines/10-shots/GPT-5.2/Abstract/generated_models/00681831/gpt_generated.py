
import cadquery as cq

import sys, os
import math
import numpy as np
import cadquery as cq

def create_cad()-> cq.Workplane:
    # --- Parameters (mm) ---
    radius = 25.0          # circle radius
    height = 20.0          # extrusion height

    # Trapezium (isosceles trapezoid) cutout near the top of the circle
    # Defined in the XY sketch plane, with the trapezium centered on the Y axis
    # and positioned so it removes a "sector-like" notch from the top.
    trap_top_y = radius * 0.98     # near the top of the circle
    trap_height = 8.0
    trap_top_w = 10.0              # shorter (top) base
    trap_bottom_w = 16.0           # longer (bottom) base

    y_top = trap_top_y
    y_bottom = trap_top_y - trap_height

    # Ensure the trapezium stays within the circle's vertical extent
    y_top = min(y_top, radius * 0.999)
    y_bottom = max(y_bottom, -radius * 0.999)

    # --- Base circle sketch ---
    wp = cq.Workplane("XY").circle(radius)

    # --- Trapezium cutout sketch (closed wire) ---
    trapezium = (
        cq.Workplane("XY")
        .polyline([
            (-trap_top_w / 2.0,    y_top),
            ( trap_top_w / 2.0,    y_top),
            ( trap_bottom_w / 2.0, y_bottom),
            (-trap_bottom_w / 2.0, y_bottom),
        ])
        .close()
    )

    # Cut the trapezium out of the circle profile, then extrude
    final_result = wp.cut(trapezium).extrude(height)

    return final_result

final_result = create_cad()

cq.exporters.export(final_result, "experiments/gpt52_agnostic_kshot/generation_20260217_120224/generated_models/00681831/gpt_generated.stl")