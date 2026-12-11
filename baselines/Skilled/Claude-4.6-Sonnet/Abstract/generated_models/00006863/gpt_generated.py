
import cadquery as cq

import sys, os
import math
import numpy as np
import cadquery as cq

def create_cad() -> cq.Workplane:
    # --- Parameters ---
    width  = 60.0   # rectangle width  (X direction)
    depth  = 40.0   # rectangle depth  (Y direction)
    height = 10.0   # extrusion height (Z direction)

    # --- Model ---
    # 1. Start on the XY plane
    # 2. Sketch a rectangle centred at the origin
    # 3. Extrude it upward along +Z
    final_result = (
        cq.Workplane("XY")
        .rect(width, depth)   # 2-D rectangle sketch
        .extrude(height)      # extrude to create a solid box
    )

    return final_result

final_result = create_cad()

cq.exporters.export(final_result, "experiments/claude_agnostic_skilled_sonnet_abstract/generation_20260224_112729/generated_models/00006863/gpt_generated.stl")