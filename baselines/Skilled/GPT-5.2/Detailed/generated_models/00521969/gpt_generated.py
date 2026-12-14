
import cadquery as cq

import sys, os
import math
import numpy as np
import cadquery as cq

def create_cad()-> cq.Workplane:
    # --- Parameters ---
    length = 0.74999
    width  = 0.73843
    height = 0.11078
    fillet_r = 0.038

    # Build a rectangular prism and fillet the vertical edges to make a rounded square/rectangle,
    # then fillet the remaining sharp edges (top/bottom perimeter) as well.
    base = cq.Workplane("XY").box(length, width, height, centered=True)

    # Fillet all edges (covers vertical edges + top/bottom perimeter edges)
    final_result = base.edges().fillet(fillet_r)

    return final_result

final_result = create_cad()

cq.exporters.export(final_result, "experiments/gpt52_agnostic_skilled_detailed/generation_20260225_155710/generated_models/00521969/gpt_generated.stl")