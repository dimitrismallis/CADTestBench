
import cadquery as cq

import sys, os
import math
import numpy as np
import cadquery as cq

def create_cad()-> cq.Workplane:
    # --- Parameters (units as provided) ---
    length = 0.19091
    width  = 0.01705
    height = 0.75

    # Centered at origin by default in CadQuery when centered=True
    final_result = (
        cq.Workplane("XY")
        .box(length, width, height, centered=True)
    )

    return final_result

final_result = create_cad()

cq.exporters.export(final_result, "experiments/gpt52_agnostic_skilled_detailed/generation_20260225_155710/generated_models/00007258/gpt_generated.stl")