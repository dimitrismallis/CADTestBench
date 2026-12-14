
import cadquery as cq

import sys, os
import math
import numpy as np
import cadquery as cq

def create_cad() -> cq.Workplane:
    # A long cylinder with radius 10mm and height 100mm
    result = (
        cq.Workplane("XY")
        .circle(10)
        .extrude(100)
    )
    return result

final_result = create_cad()

cq.exporters.export(final_result, "experiments/claude_agnostic_kshot_sonnet/generation_20260221_165625/generated_models/00003219/gpt_generated.stl")