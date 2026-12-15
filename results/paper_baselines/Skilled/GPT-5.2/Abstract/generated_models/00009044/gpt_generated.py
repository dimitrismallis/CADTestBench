
import cadquery as cq

import sys, os
import math
import numpy as np
import cadquery as cq

def create_cad()-> cq.Workplane:
    # --- Parameters (mm) ---
    cyl_diameter = 200.0   # very large diameter
    cyl_height   = 10.0    # short cylinder
    cut_diameter = 12.0    # small central cutout
    cut_depth    = None    # None => through hole

    # --- Model ---
    final_result = (
        cq.Workplane("XY")
        .cylinder(cyl_height, cyl_diameter / 2.0)
        .faces(">Z").workplane()
        .hole(cut_diameter, depth=cut_depth)
    )

    return final_result

final_result = create_cad()

cq.exporters.export(final_result, "experiments/gpt52_agnostic_skilled/generation_20260217_113152/generated_models/00009044/gpt_generated.stl")