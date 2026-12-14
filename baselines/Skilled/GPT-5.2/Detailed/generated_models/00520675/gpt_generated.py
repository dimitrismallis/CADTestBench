
import cadquery as cq

import sys, os
import math
import numpy as np
import cadquery as cq

def create_cad()-> cq.Workplane:
    # Parameters
    h = 0.6
    d = 1.5
    r = d / 2.0
    shell_thk = -0.075  # negative = inward shell

    # Build: cylinder centered on origin, then open-shell from the top face inward
    part = (
        cq.Workplane("XY")
        .cylinder(h, r, centered=True)
        .faces(">Z")
        .shell(shell_thk)  # removes selected face and shells inward
    )

    # Translate so the base (bottom face center) is at Z=0, centered on XY origin
    final_result = part.translate((0, 0, h / 2.0))

    return final_result

final_result = create_cad()

cq.exporters.export(final_result, "experiments/gpt52_agnostic_skilled_detailed/generation_20260225_155710/generated_models/00520675/gpt_generated.stl")