
import cadquery as cq

import sys, os
import math
import numpy as np
import cadquery as cq

def create_cad()-> cq.Workplane:
    # --- Your CAD generation code goes here ---
    length = 1.5
    width  = 0.83721
    height = 0.07849

    # Base centered on origin in XY, sitting on the XY plane (z=0)
    final_result = cq.Workplane("XY").box(length, width, height, centered=(True, True, False))

    return final_result

final_result = create_cad()

cq.exporters.export(final_result, "experiments/gpt52_agnostic_skilled_detailed/generation_20260225_155710/generated_models/00009863/gpt_generated.stl")