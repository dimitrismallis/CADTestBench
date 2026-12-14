
import cadquery as cq

import sys, os
import math
import numpy as np
import cadquery as cq

def create_cad()-> cq.Workplane:
    # --- Parameters (units as provided) ---
    length = 0.66788   # X direction
    width  = 0.75      # Y direction
    height = 0.32847   # extrusion in +Z

    # Centered rectangle on XY plane, extruded upward
    final_result = (
        cq.Workplane("XY")
        .rect(length, width, centered=True)
        .extrude(height)
    )

    return final_result

final_result = create_cad()

cq.exporters.export(final_result, "experiments/gpt52_agnostic_skilled_detailed/generation_20260225_155710/generated_models/00006863/gpt_generated.stl")