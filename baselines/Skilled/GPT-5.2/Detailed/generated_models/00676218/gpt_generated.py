
import cadquery as cq

import sys, os
import math
import numpy as np
import cadquery as cq

def create_cad()-> cq.Workplane:
    # --- Parameters (units as given in prompt) ---
    base_w = 1.5
    base_h = 1.5
    z_thk  = 0.023438

    margin_each_side = 0.05625  # reduction on each side
    top_w = base_w - 2 * margin_each_side
    top_h = base_h - 2 * margin_each_side

    # --- Model ---
    base = cq.Workplane("XY").rect(base_w, base_h).extrude(z_thk)

    top = (
        cq.Workplane("XY")
        .workplane(offset=z_thk)          # place on top of the base
        .rect(top_w, top_h)
        .extrude(z_thk)
    )

    final_result = base.union(top)
    return final_result

final_result = create_cad()

cq.exporters.export(final_result, "experiments/gpt52_agnostic_skilled_detailed/generation_20260225_155710/generated_models/00676218/gpt_generated.stl")