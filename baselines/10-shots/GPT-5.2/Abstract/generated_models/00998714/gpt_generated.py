
import cadquery as cq

import sys, os
import math
import numpy as np
import cadquery as cq

def create_cad()-> cq.Workplane:
    # --- Parameters (mm) ---
    side = 60.0  # triangle side length
    cut_diam = (2.0 / 3.0) * side  # semicircle diameter ~ 2/3 of side
    cut_r = cut_diam / 2.0
    thickness = 12.0  # extrusion height

    # --- Equilateral triangle (pointing down) ---
    # Place the bottom vertex at (0,0), with the triangle extending upward.
    h = (math.sqrt(3) / 2.0) * side
    p_bottom = (0.0, 0.0)
    p_left = (-side / 2.0, h)
    p_right = (side / 2.0, h)

    # --- Build 2D sketch and cut semicircle at the bottom corner ---
    # Semicircle is centered at the bottom vertex, with the arc bulging upward into the triangle.
    # We create a full circle and intersect it with a half-plane (y >= 0) to get the semicircle,
    # then cut it from the triangle.
    tri = cq.Workplane("XY").polyline([p_bottom, p_left, p_right]).close()

    semicircle = (
        cq.Workplane("XY")
        .circle(cut_r)
        .intersect(cq.Workplane("XY").rect(10 * side, 10 * side, centered=True).translate((0, 5 * side, 0)))
    )

    sketch = tri.cut(semicircle)

    # --- Extrude to 3D ---
    final_result = sketch.extrude(thickness)

    return final_result

final_result = create_cad()

cq.exporters.export(final_result, "experiments/gpt52_agnostic_kshot/generation_20260217_120224/generated_models/00998714/gpt_generated.stl")