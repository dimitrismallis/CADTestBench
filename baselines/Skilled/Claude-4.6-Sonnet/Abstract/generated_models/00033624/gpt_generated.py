
import cadquery as cq

import sys, os
import math
import numpy as np
import cadquery as cq

def create_cad() -> cq.Workplane:
    # --- Parameters ---
    length = 100.0
    width  = 30.0
    height = 8.0
    hole_diameter = 8.0
    margin = 10.0  # distance from ends to hole centers

    # --- Create the base rectangle and extrude it ---
    result = (
        cq.Workplane("XY")
        .rect(length, width)
        .extrude(height)
    )

    # --- Add two holes near each end of the rectangle ---
    # Holes are placed along the length axis, near each end
    result = (
        result
        .faces(">Z")
        .workplane()
        .pushPoints([
            (-(length / 2 - margin), 0),   # near the left end
            ( (length / 2 - margin), 0),   # near the right end
        ])
        .hole(hole_diameter)
    )

    return result

final_result = create_cad()

cq.exporters.export(final_result, "experiments/claude_agnostic_skilled_sonnet_abstract/generation_20260224_112729/generated_models/00033624/gpt_generated.stl")