
import cadquery as cq

import sys, os
import math
import numpy as np
import cadquery as cq

def create_cad() -> cq.Workplane:
    # A rectangular prism that is long (X), tall (Z), and narrow (Y)
    length = 100.0  # long dimension
    width  = 10.0   # narrow dimension
    height = 80.0   # tall dimension

    final_result = cq.Workplane("XY").box(length, width, height)
    return final_result

final_result = create_cad()

cq.exporters.export(final_result, "experiments/claude_agnostic_skilled_sonnet_abstract/generation_20260224_112729/generated_models/00007258/gpt_generated.stl")