
import cadquery as cq

import sys, os
import math
import numpy as np
import cadquery as cq

def create_cad()-> cq.Workplane:
    # --- Parameters (units as given in prompt) ---
    d1 = 0.567213
    h1 = 0.5625

    d2 = 0.266022
    h2 = 0.1875

    # --- Model ---
    base = cq.Workplane("XY").circle(d1 / 2.0).extrude(h1)

    final_result = (
        base
        .faces(">Z").workplane(centerOption="CenterOfMass")
        .circle(d2 / 2.0)
        .extrude(h2)
    )

    return final_result

final_result = create_cad()

cq.exporters.export(final_result, "experiments/gpt52_agnostic_skilled_detailed/generation_20260225_155710/generated_models/00995843/gpt_generated.stl")