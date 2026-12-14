
import cadquery as cq

import sys, os
import math
import numpy as np
import cadquery as cq

def create_cad() -> cq.Workplane:
    # Create a rectangular prism with length=0.3, width=0.7, height=0.3
    final_result = cq.Workplane("XY").box(0.3, 0.7, 0.3)
    return final_result

final_result = create_cad()

cq.exporters.export(final_result, "experiments/claude_agnostic_skilled_sonnet_detailed/generation_20260222_232431/generated_models/00003247/gpt_generated.stl")