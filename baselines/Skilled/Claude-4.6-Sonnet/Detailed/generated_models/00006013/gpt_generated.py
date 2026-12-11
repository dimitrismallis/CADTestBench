
import cadquery as cq

import sys, os
import math
import numpy as np
import cadquery as cq

def create_cad() -> cq.Workplane:
    # Create a rectangle with length=0.42 and width=0.75, then extrude by 0.015
    final_result = (
        cq.Workplane("XY")
        .rect(0.42, 0.75)
        .extrude(0.015)
    )
    return final_result

final_result = create_cad()

cq.exporters.export(final_result, "experiments/claude_agnostic_skilled_sonnet_detailed/generation_20260222_232431/generated_models/00006013/gpt_generated.stl")