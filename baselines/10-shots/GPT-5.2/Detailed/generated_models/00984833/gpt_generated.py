
import cadquery as cq

import sys, os
import math
import numpy as np
import cadquery as cq

def create_cad()-> cq.Workplane:
    # Dimensions (units as provided)
    length = 0.475652
    width_bottom = 0.049547
    width_top = 0.198188
    height = 0.317101

    # Base rectangle extruded
    base = (
        cq.Workplane("XY")
        .rect(length, width_bottom, centered=True)
        .extrude(height)
    )

    # Second rectangle (same center), extruded from the top face of the base
    top = (
        base.faces(">Z")
        .workplane()
        .rect(length, width_top, centered=True)
        .extrude(height)
    )

    final_result = top
    return final_result

final_result = create_cad()

cq.exporters.export(final_result, "experiments/gpt_KSHOT/generation_20260228_165209/generated_models/00984833/gpt_generated.stl")