
import cadquery as cq

import sys, os
import math
import numpy as np
import cadquery as cq

def create_cad()-> cq.Workplane:
    # --- Parameters (mm) ---
    plate_L = 60.0   # rectangle length (X)
    plate_W = 50.0   # rectangle width  (Y)  (close to length)
    thickness = 2.0  # thin plate

    # Trapezium (isosceles trapezoid) attached to the shorter edge (Y side)
    # Base length about 2/3 of shorter side of rectangle (shorter side is plate_W here)
    base = (2.0 / 3.0) * plate_W  # along X
    side = 0.10 * base            # angular side length
    base_angle_deg = 45.0

    # Height from base given side length and base angle
    h = side * math.sin(math.radians(base_angle_deg))
    # Horizontal inset per side
    inset = side * math.cos(math.radians(base_angle_deg))
    top = max(0.1, base - 2.0 * inset)  # ensure positive

    # Placement: attach base to the +Y (short) edge of rectangle, slightly right of center
    x_offset = 2.0  # "marginally to the right"
    y_base = plate_W / 2.0

    # --- Build 2D profile then extrude ---
    wp = cq.Workplane("XY")

    # Rectangle centered at origin
    rect = wp.rect(plate_L, plate_W)

    # Trapezium points (base on y = y_base, extending outward in +Y)
    x0 = x_offset
    pts = [
        (x0 - base / 2.0, y_base),           # left base
        (x0 + base / 2.0, y_base),           # right base
        (x0 + top / 2.0,  y_base + h),       # right top
        (x0 - top / 2.0,  y_base + h),       # left top
    ]

    trap = (
        wp
        .polyline(pts)
        .close()
    )

    profile = rect.union(trap)

    final_result = profile.extrude(thickness)
    return final_result

final_result = create_cad()

cq.exporters.export(final_result, "experiments/gpt52_agnostic_skilled/generation_20260217_113152/generated_models/00670960/gpt_generated.stl")