
import cadquery as cq

import sys, os
import math
import numpy as np
import cadquery as cq

def create_cad() -> cq.Workplane:
    # A rectangular prism that is short (low height), wide, and long
    # Length (X) = 150mm, Width (Y) = 80mm, Height (Z) = 20mm
    result = (
        cq.Workplane("XY")
        .box(150, 80, 20)
    )
    return result

final_result = create_cad()

cq.exporters.export(final_result, "experiments/claude_agnostic_kshot_sonnet/generation_20260221_165625/generated_models/00009863/gpt_generated.stl")