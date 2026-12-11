
import cadquery as cq

import sys, os
import math
import numpy as np
import cadquery as cq

def create_cad() -> cq.Workplane:
    # --- Your CAD generation code goes here ---
    # Short (height), wide (Y), and long (X) rectangular prism
    length = 100.0  # long dimension along X
    width  = 60.0   # wide dimension along Y
    height = 15.0   # short dimension along Z

    final_result = cq.Workplane("XY").box(length, width, height)
    return final_result

final_result = create_cad()

cq.exporters.export(final_result, "experiments/claude_agnostic_skilled_sonnet_abstract/generation_20260224_112729/generated_models/00009863/gpt_generated.stl")