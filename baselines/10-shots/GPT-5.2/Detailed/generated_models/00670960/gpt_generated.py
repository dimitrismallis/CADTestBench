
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

    trap_base = 0.375                  # attached to the shorter edge of rectangle
    side_len = 0.028846                # angular sides length
    base_angle_deg = 45.0

    # Derived trapezium geometry (isosceles)
    base_angle = math.radians(base_angle_deg)
    height = side_len * math.sin(base_angle)                  # vertical rise from base to top
    inset_each_side = side_len * math.cos(base_angle)         # horizontal inset on each side
    top_len = max(0.0, trap_base - 2.0 * inset_each_side)     # top base length

    # Positioning: attach trapezium base to the shorter edge of rectangle (y = +plate_wid/2)
    # Slightly to the right of center (positive X)
    x_offset = 0.03  # "slightly" right; tweak if needed

    # Build 2D sketch on XY, then extrude +Z
    wp = cq.Workplane("XY")

    # Rectangle centered at origin
    profile = wp.rect(plate_len, plate_wid)

    # Trapezium points (base on y = +plate_wid/2)
    yb = plate_wid / 2.0
    # Base endpoints
    x0 = x_offset - trap_base / 2.0
    x1 = x_offset + trap_base / 2.0
    # Top endpoints (inset inward, raised by height)
    xt0 = x0 + inset_each_side
    xt1 = x1 - inset_each_side
    yt = yb + height

    # Add trapezium as another wire on same plane, unioned via extrude of combined face
    trap = (
        wp.polyline([(x0, yb), (x1, yb), (xt1, yt), (xt0, yt)])
        .close()
    )

    # Combine and extrude
    final_result = (
        profile
        .add(trap)
        .extrude(thickness)
    )

    return final_result

final_result = create_cad()

cq.exporters.export(final_result, "experiments/gpt_KSHOT/generation_20260228_165209/generated_models/00670960/gpt_generated.stl")