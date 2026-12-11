
import cadquery as cq

import sys, os
import math
import numpy as np
import cadquery as cq

def create_cad()-> cq.Workplane:
    length = 0.74999
    width = 0.73843
    height = 0.11078
    fillet_r = 0.038

    # Create a rounded rectangle profile (rounded square-ish) and extrude
    result = (
        cq.Workplane("XY")
        .rect(length, width)
        .vertices()
        .fillet(fillet_r)          # rounds the 2D profile corners
        .extrude(height)
        .edges("|Z")               # fillet the vertical edges of the extrusion
        .fillet(fillet_r)
    )

    final_result = result
    return final_result

final_result = create_cad()

cq.exporters.export(final_result, "experiments/gpt_KSHOT/generation_20260228_165209/generated_models/00521969/gpt_generated.stl")