
import cadquery as cq

import sys, os
import math
import numpy as np
import cadquery as cq

def create_cad()-> cq.Workplane:
    # --- Parameters ---
    base_size = 40.0      # side length of the bottom square
    top_size  = 34.0      # side length of the top square (slightly smaller)
    height    = 3.0       # "marginal" extrusion height for both

    # --- Model ---
    base = cq.Workplane("XY").rect(base_size, base_size).extrude(height)

    top = (
        cq.Workplane("XY")
        .workplane(offset=height)          # start sketching on top of the base
        .rect(top_size, top_size)          # centered at same position by default
        .extrude(height)
    )

    final_result = base.union(top)
    return final_result

final_result = create_cad()

cq.exporters.export(final_result, "experiments/gpt52_agnostic_skilled/generation_20260217_113152/generated_models/00676218/gpt_generated.stl")