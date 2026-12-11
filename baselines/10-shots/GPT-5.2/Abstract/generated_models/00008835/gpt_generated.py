
import cadquery as cq

import sys, os
import math
import numpy as np
import cadquery as cq

def create_cad()-> cq.Workplane:
    # --- Your CAD generation code goes here ---
    side = 40.0          # mm, square side length
    extrusion = 200.0    # mm, "extensive" extrusion height

    final_result = (
        cq.Workplane("XY")
        .rect(side, side)
        .extrude(extrusion)
    )
    return final_result

final_result = create_cad()

cq.exporters.export(final_result, "experiments/gpt52_agnostic_kshot/generation_20260217_120224/generated_models/00008835/gpt_generated.stl")