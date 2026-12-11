
import cadquery as cq

import sys, os
import math
import numpy as np
import cadquery as cq

def create_cad() -> cq.Workplane:
    # Trapezoid dimensions
    bottom_width = 80.0   # longer base
    height       = 40.0   # height of the trapezoid
    thickness    = 5.0    # extrusion thickness

    # Base angle ≈ 70 degrees
    base_angle_deg = 70.0
    base_angle_rad = math.radians(base_angle_deg)

    # The horizontal offset from each bottom corner to the top corner
    # offset = height / tan(base_angle)
    offset = height / math.tan(base_angle_rad)

    # Top width derived from the base angle
    top_width = bottom_width - 2.0 * offset

    # Half-widths for symmetry
    bw = bottom_width / 2.0
    tw = top_width    / 2.0

    # Four vertices of the isosceles trapezium (centred at origin in XY)
    # Bottom-left, bottom-right, top-right, top-left
    half_h = height / 2.0
    vertices = [
        (-bw, -half_h),
        ( bw, -half_h),
        ( tw,  half_h),
        (-tw,  half_h),
    ]

    result = (
        cq.Workplane("XY")
        .polyline(vertices)
        .close()
        .extrude(thickness)
    )

    return result

final_result = create_cad()

cq.exporters.export(final_result, "experiments/claude_agnostic_kshot_sonnet/generation_20260221_165625/generated_models/00999141/gpt_generated.stl")