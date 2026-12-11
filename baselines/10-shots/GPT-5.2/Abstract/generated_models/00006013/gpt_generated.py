
import cadquery as cq

import sys, os
import math
import numpy as np
import cadquery as cq

def create_cad()-> cq.Workplane:
    # --- Your CAD generation code goes here ---
    length = 200.0   # "large" rectangle length (mm)
    width  = 120.0   # "large" rectangle width (mm)
    height = 2.0     # "marginal" extrusion thickness (mm)

    final_result = (
        cq.Workplane("XY")
        .rect(length, width)
        .extrude(height)
    )
    return final_result

final_result = create_cad()

cq.exporters.export(final_result, "experiments/gpt52_agnostic_kshot/generation_20260217_120224/generated_models/00006013/gpt_generated.stl")