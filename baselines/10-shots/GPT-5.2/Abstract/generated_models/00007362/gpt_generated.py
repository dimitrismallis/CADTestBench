
import cadquery as cq

import sys, os
import math
import numpy as np
import cadquery as cq

def create_cad()-> cq.Workplane:
    # --- Your CAD generation code goes here ---
    # Short (Z), wide (Y), very long (X)
    length = 300.0  # very long
    width  = 80.0   # wide
    height = 15.0   # short

    final_result = cq.Workplane("XY").box(length, width, height)
    return final_result

final_result = create_cad()

cq.exporters.export(final_result, "experiments/gpt52_agnostic_kshot/generation_20260217_120224/generated_models/00007362/gpt_generated.stl")