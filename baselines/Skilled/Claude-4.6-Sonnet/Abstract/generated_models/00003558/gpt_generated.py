
import cadquery as cq

import sys, os
import math
import numpy as np
import cadquery as cq

def create_cad() -> cq.Workplane:
    # --- Rectangular Prism ---
    length = 100  # mm along X
    width  = 60   # mm along Y
    height = 40   # mm along Z

    final_result = cq.Workplane("XY").box(length, width, height)

    return final_result

final_result = create_cad()

cq.exporters.export(final_result, "experiments/claude_agnostic_skilled_sonnet_abstract/generation_20260224_112729/generated_models/00003558/gpt_generated.stl")