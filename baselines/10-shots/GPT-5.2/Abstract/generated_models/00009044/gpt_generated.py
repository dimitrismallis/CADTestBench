
import cadquery as cq

import sys, os
import math
import numpy as np
import cadquery as cq

def create_cad()-> cq.Workplane:
    # --- Your CAD generation code goes here ---
    # Short, large-diameter cylinder
    outer_diameter = 200.0  # mm (very large)
    height = 10.0           # mm (short)

    # Small central circular cutout (through-hole)
    cutout_diameter = 10.0  # mm (small)

    final_result = (
        cq.Workplane("XY")
        .circle(outer_diameter / 2.0)
        .extrude(height)
        .faces(">Z").workplane()
        .hole(cutout_diameter)  # through cut
    )

    return final_result

final_result = create_cad()

cq.exporters.export(final_result, "experiments/gpt52_agnostic_kshot/generation_20260217_120224/generated_models/00009044/gpt_generated.stl")