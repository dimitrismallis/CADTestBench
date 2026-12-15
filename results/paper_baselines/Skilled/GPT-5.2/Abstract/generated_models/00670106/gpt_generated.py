
import cadquery as cq

import sys, os
import math
import numpy as np
import cadquery as cq

def create_cad()-> cq.Workplane:
    # --- Your CAD generation code goes here ---
    diameter = 200.0   # very large diameter (mm)
    height = 10.0      # short cylinder height (mm)

    final_result = (
        cq.Workplane("XY")
        .circle(diameter / 2.0)
        .extrude(height)
    )
    return final_result

final_result = create_cad()

cq.exporters.export(final_result, "experiments/gpt52_agnostic_skilled/generation_20260217_113152/generated_models/00670106/gpt_generated.stl")