
import cadquery as cq

import sys, os
import math
import numpy as np
import cadquery as cq

def create_cad()-> cq.Workplane:
    # --- Parameters (mm) ---
    # Rectangle: length and width close to each other
    rect_L = 80.0   # along X
    rect_W = 70.0   # along Y (shorter edge is along Y at x = +/- rect_L/2)

    # Trapezium (isosceles, slim)
    # Base length about 2/3 of the shorter side of the rectangle
    base_len = (2.0 / 3.0) * rect_W  # attaches to rectangle's shorter edge
    side_len = 0.10 * base_len       # angular sides about 1/10 of base
    base_angle_deg = 45.0            # approx 45 degrees

    # Derived trapezium geometry
    # Height from base given side length and base angle
    h = side_len * math.sin(math.radians(base_angle_deg))
    inset_each_side = side_len * math.cos(math.radians(base_angle_deg))
    top_len = max(0.5, base_len - 2.0 * inset_each_side)  # keep positive

    # Placement: attach base to the shorter edge of rectangle (x = +rect_L/2),
    # and shift trapezium center slightly to the right of the edge center (along +Y).
    y_shift = 3.0  # "marginally to the right" when looking from +X toward origin

    # Plate thickness (small amount)
    thickness = 2.0

    # --- Build 2D sketch on XY plane ---
    # Rectangle centered at origin
    rect = cq.Workplane("XY").rect(rect_L, rect_W)

    # Trapezium points (in XY), with base vertical at x = rect_L/2
    # Base endpoints:
    x0 = rect_L / 2.0
    yb1 = y_shift - base_len / 2.0
    yb2 = y_shift + base_len / 2.0

    # Top endpoints (shifted inward in Y by inset_each_side, and outward in +X by height h)
    xt = x0 + h
    yt1 = y_shift - top_len / 2.0
    yt2 = y_shift + top_len / 2.0

    trap_pts = [(x0, yb1), (x0, yb2), (xt, yt2), (xt, yt1)]

    trapezium = cq.Workplane("XY").polyline(trap_pts).close()

    # Union the two profiles and extrude
    final_result = rect.union(trapezium).extrude(thickness)

    return final_result

final_result = create_cad()

cq.exporters.export(final_result, "experiments/gpt52_agnostic_kshot/generation_20260217_120224/generated_models/00670960/gpt_generated.stl")