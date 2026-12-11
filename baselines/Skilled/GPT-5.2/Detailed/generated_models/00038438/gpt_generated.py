
import cadquery as cq

import sys, os
import math
import numpy as np
import cadquery as cq

def create_cad()-> cq.Workplane:
    # --- Parameters (units as given in prompt) ---
    length = 0.375     # long diagonal of rhombus
    width  = 0.11438   # short diagonal of rhombus
    height = 0.75      # extrusion height

    # Rhombus centered at origin, with diagonals aligned to X (length) and Y (width)
    pts = [
        ( length / 2.0, 0.0),
        ( 0.0,  width / 2.0),
        (-length / 2.0, 0.0),
        ( 0.0, -width / 2.0),
    ]

    final_result = (
        cq.Workplane("XY")
        .polyline(pts)
        .close()
        .extrude(height)
    )

    return final_result

final_result = create_cad()

cq.exporters.export(final_result, "experiments/gpt52_agnostic_skilled_detailed/generation_20260225_155710/generated_models/00038438/gpt_generated.stl")