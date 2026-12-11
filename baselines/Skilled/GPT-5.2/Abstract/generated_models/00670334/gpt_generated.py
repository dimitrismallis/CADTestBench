
import cadquery as cq

import sys, os
import math
import numpy as np
import cadquery as cq

def create_cad()-> cq.Workplane:
    # --- Parameters ---
    length = 80.0   # X size (mm)
    width  = 50.0   # Y size (mm)
    height = 10.0   # Z extrusion (mm)
    hole_d = 12.0   # hole diameter (mm)

    # --- Model ---
    final_result = (
        cq.Workplane("XY")
        .rect(length, width)          # sketch rectangle on XY
        .extrude(height)              # extrude to make a solid
        .faces(">Z").workplane()      # workplane on top face
        .hole(hole_d)                 # hole at workplane origin (center)
    )

    return final_result

final_result = create_cad()

cq.exporters.export(final_result, "experiments/gpt52_agnostic_skilled/generation_20260217_113152/generated_models/00670334/gpt_generated.stl")