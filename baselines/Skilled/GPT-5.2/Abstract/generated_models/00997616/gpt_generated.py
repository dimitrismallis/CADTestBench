
import cadquery as cq

import sys, os
import math
import numpy as np
import cadquery as cq

def create_cad()-> cq.Workplane:
    # --- Parameters (mm) ---
    rect_w = 80.0      # longer edge (X direction)
    rect_h = 40.0      # rectangle height (Y direction)
    tri_h  = 30.0      # height of isosceles triangle on top
    cut_leg = 10.0     # size of the corner cutouts (right triangles)
    thickness = 3.0    # extrusion thickness

    # --- Build 2D profile (pentagon-like with bottom corner cutouts) ---
    # Coordinate system: sketch on XY plane, +Y is "up"
    xL, xR = -rect_w / 2.0, rect_w / 2.0
    yB, yT = -rect_h / 2.0, rect_h / 2.0

    # Ensure cutouts fit
    cut_leg = min(cut_leg, rect_w / 2.0 - 0.1, rect_h - 0.1)

    # Outline points, CCW:
    # Start on bottom edge after left cut, go around, include top triangle apex, and return.
    pts = [
        (xL + cut_leg, yB),          # bottom edge (after left cut)
        (xR - cut_leg, yB),          # bottom edge (before right cut)
        (xR, yB + cut_leg),          # right cut corner point
        (xR, yT),                    # top-right of rectangle
        (0.0, yT + tri_h),           # triangle apex
        (xL, yT),                    # top-left of rectangle
        (xL, yB + cut_leg),          # left cut corner point
    ]

    profile = (
        cq.Workplane("XY")
        .polyline(pts)
        .close()
    )

    # --- Extrude to make a plate ---
    final_result = profile.extrude(thickness)

    return final_result

final_result = create_cad()

cq.exporters.export(final_result, "experiments/gpt52_agnostic_skilled/generation_20260217_113152/generated_models/00997616/gpt_generated.stl")