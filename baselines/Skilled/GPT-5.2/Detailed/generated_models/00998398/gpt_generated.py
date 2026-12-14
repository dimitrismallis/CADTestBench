
import cadquery as cq

import sys, os
import math
import numpy as np
import cadquery as cq

def create_cad()-> cq.Workplane:
    # --- Parameters (units: mm, as per CadQuery default) ---
    extrude_len   = 0.75

    mid_length    = 0.234841
    bottom_length = 0.11742

    # mid_height is provided but not used by the point definition in the prompt
    mid_height    = 0.280088

    top_height    = 0.204477
    bottom_height = 0.279461

    mid_shift     = 0.004644
    bottom_shift  = 0.002349

    # --- Define irregular pentagon points in XY plane (closed in order) ---
    p_top = (0.0, top_height)
    p_mid_left = (-mid_length / 2.0 + mid_shift, 0.0)
    p_bot_left = (-bottom_length / 2.0 + bottom_shift, -bottom_height)
    p_bot_right = (bottom_length / 2.0 + bottom_shift, -bottom_height)
    p_mid_right = (mid_length / 2.0 + mid_shift, 0.0)

    pts = [p_top, p_mid_left, p_bot_left, p_bot_right, p_mid_right]

    # Bottom edge length (shortest edge per prompt) is defined by these two points:
    bottom_edge_len = math.dist(p_bot_left, p_bot_right)
    # (Computed but not otherwise required for modeling; kept for clarity/debug)
    _ = bottom_edge_len

    # --- Build sketch and extrude into a prism ---
    final_result = (
        cq.Workplane("XY")
        .polyline(pts)
        .close()
        .extrude(extrude_len)
    )

    return final_result

final_result = create_cad()

cq.exporters.export(final_result, "experiments/gpt52_agnostic_skilled_detailed/generation_20260225_155710/generated_models/00998398/gpt_generated.stl")