
import cadquery as cq

import sys, os
import math
import numpy as np
import cadquery as cq

def create_cad() -> cq.Workplane:
    # --- Your CAD generation code goes here ---
    # Create a long cylinder with radius 10mm and height 100mm
    final_result = (
        cq.Workplane("XY")
        .cylinder(height=100, radius=10)
    )
    return final_result

final_result = create_cad()

cq.exporters.export(final_result, "experiments/claude_agnostic_skilled_sonnet_abstract/generation_20260224_112729/generated_models/00003219/gpt_generated.stl")