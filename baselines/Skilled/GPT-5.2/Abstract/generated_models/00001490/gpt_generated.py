
import cadquery as cq

import sys, os
import math
import numpy as np
import cadquery as cq

def create_cad()-> cq.Workplane:
    # --- Parameters ---
    cyl_d = 80.0     # large diameter
    cyl_h = 20.0     # shorter height (diameter > height)
    cut_d = 12.0     # small central cutout diameter

    # --- Model ---
    final_result = (
        cq.Workplane("XY")
        .circle(cyl_d / 2.0)
        .extrude(cyl_h)
        .faces(">Z")
        .workplane(centerOption="CenterOfMass")
        .hole(cut_d)  # through-hole (cuts full height)
    )

    return final_result

final_result = create_cad()

cq.exporters.export(final_result, "experiments/gpt52_agnostic_skilled/generation_20260217_113152/generated_models/00001490/gpt_generated.stl")