
import cadquery as cq

import sys, os
import math
import numpy as np
import cadquery as cq

def create_cad() -> cq.Workplane:
    # --- Parameters ---
    width = 20.0
    length = width * 2   # length is twice the width
    height = 10.0        # extrusion height

    # --- Model ---
    # Create a rectangle (length x width) on the XY plane and extrude it
    final_result = (
        cq.Workplane("XY")
        .rect(length, width)
        .extrude(height)
    )

    return final_result

final_result = create_cad()

cq.exporters.export(final_result, "experiments/claude_agnostic_skilled_sonnet_abstract/generation_20260224_112729/generated_models/00031181/gpt_generated.stl")