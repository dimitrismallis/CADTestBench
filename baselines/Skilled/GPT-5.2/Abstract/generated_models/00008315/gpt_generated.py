
import cadquery as cq

import sys, os
import math
import numpy as np
import cadquery as cq

def create_cad()-> cq.Workplane:
    # --- Your CAD generation code goes here ---
    # Dimensions (mm): very long in X, very narrow in Y, tall in Z
    length_x = 300.0
    width_y  = 10.0
    height_z = 80.0

    final_result = (
        cq.Workplane("XY")
        .box(length_x, width_y, height_z, centered=True)
    )
    return final_result

final_result = create_cad()

cq.exporters.export(final_result, "experiments/gpt52_agnostic_skilled/generation_20260217_113152/generated_models/00008315/gpt_generated.stl")