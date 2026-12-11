
import cadquery as cq

import sys, os
import math
import numpy as np
import cadquery as cq

def create_cad()-> cq.Workplane:
    # --- Parameters (units as given in prompt) ---
    plate_len = 0.75
    plate_wid = 0.605769
    thickness = 0.018035

    # Trapezium (isosceles trapezoid) attached to the shorter edge of the rectangle
    trap_base = 0.375                 # base length along the short edge
    side_len = 0.028846               # length of each angled side
    base_angle_deg = 45.0             # base angle at the base corners

    # Derived trapezoid geometry:
    # For an isosceles trapezoid with base angle theta and side length s:
    # height h = s*sin(theta)
    # horizontal inset per side dx = s*cos(theta)
    theta = math.radians(base_angle_deg)
    h = side_len * math.sin(theta)
    dx = side_len * math.cos(theta)
    top_len = max(trap_base - 2.0 * dx, 0.0)

    # Positioning: attach base to the +X short edge of the plate.
    # Shift trapezoid center slightly to the right of the short-edge center (i.e., +Y).
    y_offset = 0.03  # "slightly" (tweakable)

    # Build a single 2D profile (plate + trapezoid) on XY, then extrude
    # Plate is centered at origin; its +X edge is at x = plate_len/2
    x_edge = plate_len / 2.0

    # Trapezoid points (in XY), base lies on x = x_edge, extends in +X by height h
    # Base endpoints:
    y0 = y_offset
    p1 = (x_edge, y0 - trap_base / 2.0)
    p2 = (x_edge, y0 + trap_base / 2.0)
    # Top endpoints (inset by dx on each side, at x = x_edge + h):
    p3 = (x_edge + h, y0 + top_len / 2.0)
    p4 = (x_edge + h, y0 - top_len / 2.0)

    profile = (
        cq.Workplane("XY")
        # Base plate
        .rect(plate_len, plate_wid)
        # Add trapezoid as an additional wire (same sketch), fused on extrude
        .moveTo(p1[0], p1[1])
        .lineTo(p2[0], p2[1])
        .lineTo(p3[0], p3[1])
        .lineTo(p4[0], p4[1])
        .close()
    )

    final_result = profile.extrude(thickness)
    return final_result

final_result = create_cad()

cq.exporters.export(final_result, "experiments/gpt52_agnostic_skilled_detailed/generation_20260225_155710/generated_models/00670960/gpt_generated.stl")