
import cadquery as cq

import sys, os
import math
import numpy as np
import cadquery as cq

def create_cad() -> cq.Workplane:
    # Create a circular sketch with radius 0.75 and extrude it 0.20923 units high
    final_result = (
        cq.Workplane("XY")
        .circle(0.75)
        .extrude(0.20923)
    )
    return final_result

final_result = create_cad()

cq.exporters.export(final_result, "experiments/claude_agnostic_skilled_sonnet_detailed/generation_20260222_232431/generated_models/00000007/gpt_generated.stl")