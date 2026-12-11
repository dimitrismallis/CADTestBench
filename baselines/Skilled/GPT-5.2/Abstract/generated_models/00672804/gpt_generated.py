
import cadquery as cq

import sys, os
import math
import numpy as np
import cadquery as cq

def create_cad()-> cq.Workplane:
    # --- Parameters ---
    square_size = 40.0      # side length of the square (mm)
    thickness   = 3.0       # slight extrusion thickness (mm)
    hole_d      = 1.0       # very small hole diameter (mm)

    # --- Model ---
    final_result = (
        cq.Workplane("XY")
        .rect(square_size, square_size)
        .extrude(thickness)
        .faces(">Z").workplane()
        .hole(hole_d)  # centered by default at (0,0)
    )

    return final_result

final_result = create_cad()

cq.exporters.export(final_result, "experiments/gpt52_agnostic_skilled/generation_20260217_113152/generated_models/00672804/gpt_generated.stl")