
import cadquery as cq

import sys, os
import math
import numpy as np
import cadquery as cq

def create_cad()-> cq.Workplane:
    # --- Parameters (units as given) ---
    length = 0.75
    width = 0.375
    height = 0.015611

    hole_d = 0.09375
    pad = 0.015625

    # Hole center location relative to rectangle center
    x_hole = (length / 2.0) - pad
    y_hole = (width / 2.0) - pad

    # --- Model ---
    final_result = (
        cq.Workplane("XY")
        .box(length, width, height, centered=(True, True, False))  # bottom on Z=0
        .faces(">Z").workplane(centerOption="CenterOfMass")
        .center(x_hole, y_hole)
        .hole(hole_d)
    )

    return final_result

final_result = create_cad()

cq.exporters.export(final_result, "experiments/gpt52_agnostic_skilled_detailed/generation_20260225_155710/generated_models/00672352/gpt_generated.stl")