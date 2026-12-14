
import cadquery as cq

import sys, os
import math
import numpy as np
import cadquery as cq

def create_cad() -> cq.Workplane:
    width = 20   # mm
    length = width * 2  # 40mm — length is twice the width
    height = 10  # mm extrusion depth

    result = (
        cq.Workplane("XY")
        .rect(length, width)
        .extrude(height)
    )
    return result

final_result = create_cad()

cq.exporters.export(final_result, "experiments/claude_agnostic_kshot_sonnet/generation_20260221_165625/generated_models/00031181/gpt_generated.stl")