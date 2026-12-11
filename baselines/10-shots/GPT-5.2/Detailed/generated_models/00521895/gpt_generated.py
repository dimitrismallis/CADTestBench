
import cadquery as cq

import sys, os
import math
import numpy as np
import cadquery as cq

def create_cad()-> cq.Workplane:
    # Dimensions (units)
    length = 1.0
    width = 0.75
    height = 0.75

    cyl_diameter = 0.5
    cyl_radius = cyl_diameter / 2.0

    # Rectangular prism
    base = (
        cq.Workplane("XY")
        .rect(length, width)
        .extrude(height)
    )

    # Hollow cylinder (a through-hole of diameter 0.5) centered on the prism
    final_result = (
        base
        .faces(">Z").workplane()
        .hole(cyl_diameter)
    )

    return final_result

final_result = create_cad()

cq.exporters.export(final_result, "experiments/gpt_KSHOT/generation_20260228_165209/generated_models/00521895/gpt_generated.stl")