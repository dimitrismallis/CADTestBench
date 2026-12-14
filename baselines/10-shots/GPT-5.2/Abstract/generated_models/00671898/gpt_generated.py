
import cadquery as cq

import sys, os
import math
import numpy as np
import cadquery as cq

def create_cad()-> cq.Workplane:
    # --- Parameters (mm) ---
    thickness = 20.0  # extrusion thickness in +Z

    # Triangle base widths (along X)
    w_left = 35.0
    w_center = 40.0  # equilateral => height = w_center*sqrt(3)/2
    w_right = 30.0

    # Heights (along Y) for the scalene side triangles
    h_left = 28.0
    h_right = 22.0

    # Apex X offsets within each base segment to make them scalene (not centered)
    # Must be between 0 and width to keep the apex above the base segment.
    apex_offset_left = 10.0
    apex_offset_right = 18.0

    # --- Derived values ---
    h_center = (w_center * math.sqrt(3.0)) / 2.0  # equilateral triangle height

    # Build a single closed "mountain range" profile as a polyline:
    # Start at leftmost base, go to each apex, then to each base junction, etc.
    x0 = 0.0
    x1 = x0 + w_left
    x2 = x1 + w_center
    x3 = x2 + w_right

    # Apex points
    left_apex = (x0 + apex_offset_left, h_left)
    center_apex = (x1 + w_center / 2.0, h_center)
    right_apex = (x2 + apex_offset_right, h_right)

    pts = [
        (x0, 0.0),          # left base start
        left_apex,          # left peak
        (x1, 0.0),          # left/center base junction
        center_apex,        # center peak (equilateral)
        (x2, 0.0),          # center/right base junction
        right_apex,         # right peak
        (x3, 0.0),          # right base end
    ]

    profile = (
        cq.Workplane("XY")
        .polyline(pts)
        .close()
    )

    final_result = profile.extrude(thickness)

    return final_result

final_result = create_cad()

cq.exporters.export(final_result, "experiments/gpt52_agnostic_kshot/generation_20260217_120224/generated_models/00671898/gpt_generated.stl")