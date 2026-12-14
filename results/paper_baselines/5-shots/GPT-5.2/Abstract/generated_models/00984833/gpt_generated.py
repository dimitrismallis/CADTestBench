
import cadquery as cq

import sys, os
import math
import numpy as np
import cadquery as cq

def create_cad()-> cq.Workplane:
    # Parameters (mm)
    length = 80.0
    width1 = 50.0
    width2 = 40.0  # slightly smaller width, same length
    height = 10.0  # extrusion height for both tiers

    # Base tier: centered rectangle extruded up
    base = (
        cq.Workplane("XY")
        .rect(length, width1)
        .extrude(height)
    )

    # Top tier: same center, same length, smaller width; extruded same amount on top of base
    top = (
        base.faces(">Z")
        .workplane()
        .rect(length, width2, centered=True)
        .extrude(height)
    )

    final_result = top
    return final_result

final_result = create_cad()

cq.exporters.export(final_result, "experiments/gpt52_agnostic_kshot/generation_20260217_120224/generated_models/00984833/gpt_generated.stl")