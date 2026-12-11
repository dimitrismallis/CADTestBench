
import cadquery as cq

import sys, os
import math
import numpy as np
import cadquery as cq

def create_cad()-> cq.Workplane:
    # --- Your CAD generation code goes here ---
    length = 200.0  # long dimension (X)
    width  = 30.0   # (Y)
    height = 20.0   # (Z)

    final_result = cq.Workplane("XY").box(length, width, height, centered=True)
    return final_result

final_result = create_cad()

cq.exporters.export(final_result, "experiments/gpt52_agnostic_skilled/generation_20260217_113152/generated_models/00003247/gpt_generated.stl")