
import cadquery as cq

import sys, os
import math
import numpy as np
import cadquery as cq

def create_cad()-> cq.Workplane:
    # --- Parameters (units as given in prompt) ---
    side = 0.929516
    height = 0.3

    # Semicircle cutout: diameter is ~2/3 of side
    semi_d = (2.0 / 3.0) * side  # ~0.619677
    semi_r = semi_d / 2.0

    # Equilateral triangle geometry (pointing down)
    tri_h = (math.sqrt(3) / 2.0) * side
    v_bottom = (0.0, -2.0 * tri_h / 3.0)   # bottom vertex (apex)
    v_left   = (-side / 2.0, tri_h / 3.0)  # top-left
    v_right  = ( side / 2.0, tri_h / 3.0)  # top-right

    # Build 2D profile: triangle minus a semicircle at the bottom corner.
    # The semicircle is centered at the bottom vertex, with its diameter along the base line (horizontal),
    # so the arc bulges upward into the triangle.
    wp = cq.Workplane("XY")

    profile = (
        wp
        # Triangle (add)
        .moveTo(*v_bottom)
        .lineTo(*v_left)
        .lineTo(*v_right)
        .close()
        # Semicircle cutout (subtract)
        .moveTo(v_bottom[0] - semi_r, v_bottom[1])  # left end of diameter
        .radiusArc((v_bottom[0] + semi_r, v_bottom[1]), semi_r)  # arc to right end, bulging upward
        .lineTo(v_bottom[0] - semi_r, v_bottom[1])  # close along diameter
        .close()
        .extrude(height)
    )

    final_result = profile
    return final_result

final_result = create_cad()

cq.exporters.export(final_result, "experiments/gpt52_agnostic_skilled_detailed/generation_20260225_155710/generated_models/00998714/gpt_generated.stl")