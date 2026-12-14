
import cadquery as cq

import sys, os
import math
import numpy as np
import cadquery as cq

def create_cad() -> cq.Workplane:
    # A rectangular prism that is long (X), tall (Z), and narrow (Y)
    length = 120  # mm - long dimension
    height = 80   # mm - tall dimension
    width  = 15   # mm - narrow dimension

    result = (
        cq.Workplane("XY")
        .box(length, width, height)
    )
    return result

final_result = create_cad()

cq.exporters.export(final_result, "experiments/claude_agnostic_kshot_sonnet/generation_20260221_165625/generated_models/00007258/gpt_generated.stl")