
import cadquery as cq

import sys, os
import math
import numpy as np
import cadquery as cq

def create_cad()-> cq.Workplane:
    # Parameters (mm)
    base_side = 40.0          # side length of the bottom square
    top_side = 34.0           # side length of the top square (slightly smaller)
    height = 3.0              # "marginal" extrusion height for each square

    # Bottom square extruded
    base = (
        cq.Workplane("XY")
        .rect(base_side, base_side)
        .extrude(height)
    )

    # Top square extruded from the top face of the base, centered
    top = (
        base.faces(">Z")
        .workplane()
        .rect(top_side, top_side)
        .extrude(height)
    )

    final_result = top
    return final_result

final_result = create_cad()

cq.exporters.export(final_result, "experiments/gpt52_agnostic_kshot/generation_20260217_120224/generated_models/00676218/gpt_generated.stl")