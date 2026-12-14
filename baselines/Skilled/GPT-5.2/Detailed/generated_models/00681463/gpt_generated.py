
import cadquery as cq

import sys, os
import math
import numpy as np
import cadquery as cq

def create_cad()-> cq.Workplane:
    # --- Parameters (units as provided) ---
    length = 1.5
    width = 0.004152
    height = 0.720946
    fillet_r = 0.077855

    # Base rectangular solid (length along X, width along Y, height along Z)
    base = cq.Workplane("XY").box(length, width, height, centered=True)

    # Fillet the edges that run along the length direction (parallel to X axis)
    # These are the edges with direction parallel to X: "|X"
    final_result = base.edges("|X").fillet(fillet_r)

    return final_result

final_result = create_cad()

cq.exporters.export(final_result, "experiments/gpt52_agnostic_skilled_detailed/generation_20260225_155710/generated_models/00681463/gpt_generated.stl")