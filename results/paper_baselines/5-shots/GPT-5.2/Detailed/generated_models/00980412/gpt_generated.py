
import cadquery as cq

import sys, os
import math
import numpy as np
import cadquery as cq

def create_cad()-> cq.Workplane:
    # Dimensions (units as provided)
    base_len = 0.037173
    height_len = 0.759401
    thickness = 0.015931

    # Wall thickness for the "hollow" triangular rack (chosen as a fraction of the base)
    # Ensures the inner triangle remains valid even with a very small base.
    wall = base_len * 0.25
    wall = min(wall, height_len * 0.1)

    # Outer right triangle points (right angle at origin)
    outer_pts = [(0.0, 0.0), (base_len, 0.0), (0.0, height_len)]

    # Inner right triangle points (offset inward from the two legs and hypotenuse)
    # For a right triangle with legs along axes, an inward offset by "wall" gives:
    # x >= wall, y >= wall, and x/base + y/height <= 1 - wall * sqrt(1/base^2 + 1/height^2)
    k = math.sqrt((1.0 / (base_len * base_len)) + (1.0 / (height_len * height_len)))
    c_inner = 1.0 - wall * k

    # Clamp to keep a valid inner triangle
    c_inner = max(c_inner, 0.05)

    inner_pts = [
        (wall, wall),
        (base_len * c_inner, wall),
        (wall, height_len * c_inner),
    ]

    # Build hollow triangle (outer minus inner) and extrude
    outer = cq.Workplane("XY").polyline(outer_pts).close()
    inner = cq.Workplane("XY").polyline(inner_pts).close()

    final_result = (
        outer
        .cut(inner)
        .extrude(thickness)
    )

    return final_result

final_result = create_cad()

cq.exporters.export(final_result, "experiments/gpt_KSHOT/generation_20260228_165209/generated_models/00980412/gpt_generated.stl")