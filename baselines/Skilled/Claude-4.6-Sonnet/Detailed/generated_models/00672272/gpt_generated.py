
import cadquery as cq

import sys, os
import math
import numpy as np
import cadquery as cq

def create_cad() -> cq.Workplane:
    # --- Parameters ---
    rect_length = 0.647727
    rect_width  = 0.051136
    rect_height = 0.025568

    sq_length = rect_length / 16   # ≈ 0.040483
    sq_width  = rect_width         # 0.051136
    sq_height = rect_height / 3    # ≈ 0.008523

    # --- Base rectangle ---
    base = (
        cq.Workplane("XY")
        .rect(rect_length, rect_width)
        .extrude(rect_height)
    )

    # --- Small squares on the shorter edges ---
    # The rectangle is centered at origin, so its ends are at ±rect_length/2
    # Each square is centered on the short edge, offset outward by sq_length/2
    left_x  = -(rect_length / 2) - (sq_length / 2)
    right_x =  (rect_length / 2) + (sq_length / 2)

    # The squares sit on the top face of the base (z = rect_height)
    # and extrude upward by sq_height
    left_sq = (
        cq.Workplane("XY")
        .workplane(offset=rect_height)
        .center(left_x, 0)
        .rect(sq_length, sq_width)
        .extrude(sq_height)
    )

    right_sq = (
        cq.Workplane("XY")
        .workplane(offset=rect_height)
        .center(right_x, 0)
        .rect(sq_length, sq_width)
        .extrude(sq_height)
    )

    # --- Combine all parts ---
    final_result = base.union(left_sq).union(right_sq)

    return final_result

final_result = create_cad()

cq.exporters.export(final_result, "experiments/claude_agnostic_skilled_sonnet_detailed/generation_20260222_232431/generated_models/00672272/gpt_generated.stl")