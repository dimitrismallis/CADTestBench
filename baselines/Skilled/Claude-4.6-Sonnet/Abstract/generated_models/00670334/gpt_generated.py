
import cadquery as cq

import sys, os
import math
import numpy as np
import cadquery as cq

def create_cad() -> cq.Workplane:
    # --- Parameters ---
    length = 80.0   # rectangle length (X direction)
    width  = 50.0   # rectangle width (Y direction)
    height = 10.0   # extrusion height (Z direction)
    hole_d = 15.0   # diameter of the center hole

    # --- Create the rectangular base by sketching and extruding ---
    result = (
        cq.Workplane("XY")
        .rect(length, width)       # 2D rectangle sketch centered at origin
        .extrude(height)           # extrude upward along +Z
    )

    # --- Add a circular hole at the center of the top face ---
    result = (
        result
        .faces(">Z")               # select the top face
        .workplane()               # set workplane on top face
        .hole(hole_d)              # drill a through-hole at the center
    )

    return result

final_result = create_cad()

cq.exporters.export(final_result, "experiments/claude_agnostic_skilled_sonnet_abstract/generation_20260224_112729/generated_models/00670334/gpt_generated.stl")