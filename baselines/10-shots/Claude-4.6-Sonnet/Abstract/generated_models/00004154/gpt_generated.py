
import cadquery as cq

import sys, os
import math
import numpy as np
import cadquery as cq

def create_cad() -> cq.Workplane:
    # Parameters
    width = 80       # mm
    height = 50      # mm
    thickness = 10   # mm
    radius = 8       # corner fillet radius in mm

    result = (
        cq.Workplane("XY")
        .rect(width, height)
        .vertices()
        .fillet(radius)
        .extrude(thickness)
    )

    return result

final_result = create_cad()

cq.exporters.export(final_result, "experiments/claude_agnostic_kshot_sonnet/generation_20260221_165625/generated_models/00004154/gpt_generated.stl")