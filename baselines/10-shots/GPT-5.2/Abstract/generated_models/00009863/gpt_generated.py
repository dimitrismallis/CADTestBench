
import cadquery as cq

import sys, os
import math
import numpy as np
import cadquery as cq

def create_cad()-> cq.Workplane:
    # --- Your CAD generation code goes here ---
    # Short (Z), wide (Y), and long (X) rectangular prism
    length = 200.0  # X
    width  = 80.0   # Y
    height = 20.0   # Z (short)

    final_result = cq.Workplane("XY").box(length, width, height)
    return final_result

final_result = create_cad()

cq.exporters.export(final_result, "experiments/gpt52_agnostic_kshot/generation_20260217_120224/generated_models/00009863/gpt_generated.stl")