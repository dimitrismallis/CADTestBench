
import cadquery as cq

import sys, os
import math
import numpy as np
import cadquery as cq

def create_cad() -> cq.Workplane:
    # --- Parameters ---
    length = 200.0   # mm - large rectangle length
    width  = 120.0   # mm - large rectangle width
    height =   2.0   # mm - marginal extrusion height

    # --- Model ---
    final_result = (
        cq.Workplane("XY")
        .rect(length, width)
        .extrude(height)
    )

    return final_result

final_result = create_cad()

cq.exporters.export(final_result, "experiments/claude_agnostic_skilled_sonnet_abstract/generation_20260224_112729/generated_models/00006013/gpt_generated.stl")