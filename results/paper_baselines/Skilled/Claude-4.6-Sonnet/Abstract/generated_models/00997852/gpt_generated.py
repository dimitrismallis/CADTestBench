
import cadquery as cq

import sys, os
import math
import numpy as np
import cadquery as cq

def create_cad() -> cq.Workplane:
    # --- Parameters ---
    # Base rectangle dimensions
    base_length = 80.0
    base_width  = 60.0
    base_height = 10.0

    # Top (smaller) rectangle dimensions
    top_length = 55.0
    top_width  = 40.0
    top_height = 10.0

    # --- Base tier ---
    base = (
        cq.Workplane("XY")
        .rect(base_length, base_width)   # sketch base rectangle centered at origin
        .extrude(base_height)            # extrude upward
    )

    # --- Top tier ---
    # Select the top face of the base, create a new workplane, then sketch and extrude
    final_result = (
        base
        .faces(">Z")                     # select the top face of the base
        .workplane()                     # create a workplane on that face
        .rect(top_length, top_width)     # sketch smaller rectangle, centered at same point
        .extrude(top_height)             # extrude upward to form the second tier
    )

    return final_result

final_result = create_cad()

cq.exporters.export(final_result, "experiments/claude_agnostic_skilled_sonnet_abstract/generation_20260224_112729/generated_models/00997852/gpt_generated.stl")