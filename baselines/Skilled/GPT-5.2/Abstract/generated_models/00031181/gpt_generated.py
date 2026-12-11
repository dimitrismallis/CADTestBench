
import cadquery as cq

import sys, os
import math
import numpy as np
import cadquery as cq

def create_cad()-> cq.Workplane:
    # --- Your CAD generation code goes here ---
    width = 20.0
    length = 2.0 * width
    height = 10.0

    final_result = (
        cq.Workplane("XY")
        .rect(length, width)
        .extrude(height)
    )
    return final_result

final_result = create_cad()

cq.exporters.export(final_result, "experiments/gpt52_agnostic_skilled/generation_20260217_113152/generated_models/00031181/gpt_generated.stl")