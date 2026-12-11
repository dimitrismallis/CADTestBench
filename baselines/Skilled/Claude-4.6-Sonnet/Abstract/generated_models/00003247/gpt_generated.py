
import cadquery as cq

import sys, os
import math
import numpy as np
import cadquery as cq

def create_cad() -> cq.Workplane:
    # --- Long rectangular prism ---
    # Dimensions: long in X, moderate in Y, short in Z
    length = 100.0  # long dimension
    width  = 20.0   # moderate dimension
    height = 10.0   # short dimension

    final_result = cq.Workplane("XY").box(length, width, height)
    return final_result

final_result = create_cad()

cq.exporters.export(final_result, "experiments/claude_agnostic_skilled_sonnet_abstract/generation_20260224_112729/generated_models/00003247/gpt_generated.stl")