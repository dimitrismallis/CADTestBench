
import cadquery as cq

import sys, os
import math
import numpy as np
import cadquery as cq

def create_cad() -> cq.Workplane:
    # A short cylinder with a very large diameter
    # Large diameter: 200mm, Short height: 20mm
    result = (
        cq.Workplane("XY")
        .circle(100)   # radius = 100mm → diameter = 200mm
        .extrude(20)   # short height of 20mm
    )
    return result

final_result = create_cad()

cq.exporters.export(final_result, "experiments/claude_agnostic_kshot_sonnet/generation_20260221_165625/generated_models/00670106/gpt_generated.stl")