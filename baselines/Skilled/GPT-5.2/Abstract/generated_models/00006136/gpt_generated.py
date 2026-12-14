
import cadquery as cq

import sys, os
import math
import numpy as np
import cadquery as cq

def create_cad()-> cq.Workplane:
    # --- Your CAD generation code goes here ---
    # Parameters (mm)
    base = 60.0      # length along +X
    height = 40.0    # length along +Y
    thickness = 10.0 # extrusion along +Z

    # Right triangle in XY plane with right angle at origin:
    # (0,0) -> (base,0) -> (0,height) -> close
    final_result = (
        cq.Workplane("XY")
        .moveTo(0, 0)
        .lineTo(base, 0)
        .lineTo(0, height)
        .close()
        .extrude(thickness)
    )

    return final_result

final_result = create_cad()

cq.exporters.export(final_result, "experiments/gpt52_agnostic_skilled/generation_20260217_113152/generated_models/00006136/gpt_generated.stl")