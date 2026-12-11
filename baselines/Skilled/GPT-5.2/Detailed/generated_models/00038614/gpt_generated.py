
import cadquery as cq

import sys, os
import math
import numpy as np
import cadquery as cq

def create_cad()-> cq.Workplane:
    # --- Parameters (units as provided) ---
    outer_len = 1.5
    outer_wid = 1.5
    padding = 0.17649
    height = 0.00265

    inner_len = outer_len - 2 * padding
    inner_wid = outer_wid - 2 * padding
    if inner_len <= 0 or inner_wid <= 0:
        raise ValueError("Padding is too large: inner opening would be non-positive.")

    # --- Model: square frame (rectangular ring) extruded in +Z ---
    final_result = (
        cq.Workplane("XY")
        .rect(outer_len, outer_wid)
        .rect(inner_len, inner_wid)   # second wire becomes an inner cutout in the same face
        .extrude(height)
    )

    return final_result

final_result = create_cad()

cq.exporters.export(final_result, "experiments/gpt52_agnostic_skilled_detailed/generation_20260225_155710/generated_models/00038614/gpt_generated.stl")