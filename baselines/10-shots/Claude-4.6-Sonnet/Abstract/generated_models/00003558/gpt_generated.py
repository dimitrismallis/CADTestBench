
import cadquery as cq

import sys, os
import math
import numpy as np
import cadquery as cq

def create_cad() -> cq.Workplane:
    # Create a rectangular prism (box) with dimensions 80mm x 60mm x 40mm
    result = (
        cq.Workplane("XY")
        .box(80, 60, 40)
    )
    return result

final_result = create_cad()

cq.exporters.export(final_result, "experiments/claude_agnostic_kshot_sonnet/generation_20260221_165625/generated_models/00003558/gpt_generated.stl")