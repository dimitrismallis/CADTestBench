
import cadquery as cq

import sys, os
import math
import numpy as np
import cadquery as cq

def create_cad()-> cq.Workplane:
    # --- Your CAD generation code goes here ---
    outer_diameter = 100.0   # large diameter
    height = 30.0            # shorter than diameter
    cutout_diameter = 12.0   # small central through cut

    final_result = (
        cq.Workplane("XY")
        .circle(outer_diameter / 2.0)
        .extrude(height)
        .faces(">Z").workplane()
        .hole(cutout_diameter)  # through-hole along Z, centered
    )
    return final_result

final_result = create_cad()

cq.exporters.export(final_result, "experiments/gpt52_agnostic_kshot/generation_20260217_120224/generated_models/00001490/gpt_generated.stl")