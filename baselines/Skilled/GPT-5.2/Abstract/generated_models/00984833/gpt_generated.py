
import cadquery as cq

import sys, os
import math
import numpy as np
import cadquery as cq

def create_cad()-> cq.Workplane:
    # --- Your CAD generation code goes here ---
    # Parameters (mm)
    length = 80.0
    width1 = 50.0
    width2 = 40.0  # slightly smaller width, same length
    height = 15.0  # extrude amount for both tiers

    # Base tier: rectangle extruded up from XY plane
    base = cq.Workplane("XY").rect(length, width1).extrude(height)

    # Top tier: centered on the same origin, extruded the same amount, fused to base
    top = (
        base
        .faces(">Z")
        .workplane()
        .rect(length, width2)
        .extrude(height, combine=True)
    )

    final_result = top
    return final_result

final_result = create_cad()

cq.exporters.export(final_result, "experiments/gpt52_agnostic_skilled/generation_20260217_113152/generated_models/00984833/gpt_generated.stl")