
import cadquery as cq

import sys, os
import math
import numpy as np
import cadquery as cq

def create_cad()-> cq.Workplane:
    # --- Your CAD generation code goes here ---
    radius = 10.0     # mm
    height = 500.0    # mm (very long)

    final_result = (
        cq.Workplane("XY")
        .circle(radius)
        .extrude(height)
    )
    return final_result

final_result = create_cad()

cq.exporters.export(final_result, "experiments/gpt52_agnostic_kshot/generation_20260217_120224/generated_models/00001411/gpt_generated.stl")