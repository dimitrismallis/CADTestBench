
import cadquery as cq

import sys, os
import math
import numpy as np
import cadquery as cq

def create_cad()-> cq.Workplane:
    # --- Parameters (units as given in prompt) ---
    cyl_d = 0.95
    cyl_r = cyl_d / 2.0
    cyl_h = 0.475

    rect_w = 0.76   # ~4/5 of cylinder diameter
    rect_l = 0.70
    rect_extrude_h = 0.2375  # ~half of cylinder height

    # --- Build base cylinder ---
    base = cq.Workplane("XY").circle(cyl_r).extrude(cyl_h)

    # --- Add centered rectangular boss on top face ---
    boss = (
        base
        .faces(">Z").workplane(centerOption="CenterOfMass")
        .rect(rect_w, rect_l)
        .extrude(rect_extrude_h, combine=True)
    )

    final_result = boss
    return final_result

final_result = create_cad()

cq.exporters.export(final_result, "experiments/gpt52_agnostic_skilled_detailed/generation_20260225_155710/generated_models/00672355/gpt_generated.stl")