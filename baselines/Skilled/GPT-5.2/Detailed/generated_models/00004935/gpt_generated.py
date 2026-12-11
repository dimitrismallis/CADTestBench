
import cadquery as cq

import sys, os
import math
import numpy as np
import cadquery as cq

def create_cad()-> cq.Workplane:
    # --- Parameters (units as given in prompt) ---
    base_d = 1.5
    base_h = 0.114796

    top_d = 1.17857
    top_h = 0.306123

    # --- Base cylinder (extruded circle) ---
    base = cq.Workplane("XY").circle(base_d / 2.0).extrude(base_h)

    # --- Top cylinder (extruded circle), then translate up by base height ---
    top = (
        cq.Workplane("XY")
        .circle(top_d / 2.0)
        .extrude(top_h)
        .translate((0, 0, base_h))
    )

    # --- Combine into final solid ---
    final_result = base.union(top)

    return final_result

final_result = create_cad()

cq.exporters.export(final_result, "experiments/gpt52_agnostic_skilled_detailed/generation_20260225_155710/generated_models/00004935/gpt_generated.stl")