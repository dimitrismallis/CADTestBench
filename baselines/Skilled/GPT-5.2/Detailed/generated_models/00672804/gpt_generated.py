
import cadquery as cq

import sys, os
import math
import numpy as np
import cadquery as cq

def create_cad()-> cq.Workplane:
    # --- Parameters (units as given in prompt) ---
    side = 1.5
    height = 0.1125
    hole_d = 0.15

    # --- Model ---
    final_result = (
        cq.Workplane("XY")
        .rect(side, side)
        .extrude(height)
        .faces(">Z")
        .workplane(centerOption="CenterOfMass")
        .hole(hole_d)
    )

    return final_result

final_result = create_cad()

cq.exporters.export(final_result, "experiments/gpt52_agnostic_skilled_detailed/generation_20260225_155710/generated_models/00672804/gpt_generated.stl")