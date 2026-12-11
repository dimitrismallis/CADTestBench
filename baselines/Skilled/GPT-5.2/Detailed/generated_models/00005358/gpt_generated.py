
import cadquery as cq

import sys, os
import math
import numpy as np
import cadquery as cq

def create_cad()-> cq.Workplane:
    # --- Parameters (units as provided) ---
    height = 0.01463
    outer_d = 1.5
    inner_d = 1.45232

    outer_r = outer_d / 2.0
    inner_r = inner_d / 2.0

    # --- Model: simple ring (washer) ---
    final_result = (
        cq.Workplane("XY")
        .circle(outer_r)
        .circle(inner_r)
        .extrude(height)
    )

    return final_result

final_result = create_cad()

cq.exporters.export(final_result, "experiments/gpt52_agnostic_skilled_detailed/generation_20260225_155710/generated_models/00005358/gpt_generated.stl")