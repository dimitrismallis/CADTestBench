
import cadquery as cq

import sys, os
import math
import numpy as np
import cadquery as cq

def create_cad()-> cq.Workplane:
    # --- Parameters (units are mm by default in CadQuery) ---
    base_len = 1.04094
    height = 0.465517
    extrude_h = 0.75

    # Right triangle in XY plane with right angle at origin:
    # Points: (0,0), (base_len,0), (0,height)
    tri = (
        cq.Workplane("XY")
        .moveTo(0, 0)
        .lineTo(base_len, 0)
        .lineTo(0, height)
        .close()
    )

    final_result = tri.extrude(extrude_h)
    return final_result

final_result = create_cad()

cq.exporters.export(final_result, "experiments/gpt52_agnostic_skilled_detailed/generation_20260225_155710/generated_models/00006136/gpt_generated.stl")