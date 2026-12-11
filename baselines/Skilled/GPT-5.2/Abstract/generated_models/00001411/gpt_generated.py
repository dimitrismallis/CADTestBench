
import cadquery as cq

import sys, os
import math
import numpy as np
import cadquery as cq

def create_cad()-> cq.Workplane:
    # --- Your CAD generation code goes here ---
    radius = 10.0
    height = 500.0  # "very long" along +Z

    final_result = cq.Workplane("XY").cylinder(height, radius)

    return final_result

final_result = create_cad()

cq.exporters.export(final_result, "experiments/gpt52_agnostic_skilled/generation_20260217_113152/generated_models/00001411/gpt_generated.stl")