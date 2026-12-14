
import cadquery as cq

import sys, os
import math
import numpy as np
import cadquery as cq

def create_cad() -> cq.Workplane:
    # --- Parameters ---
    length = 1.5
    width  = 0.004152
    height = 0.720946
    fillet_radius = 0.077855

    # --- Build the rectangular box ---
    box = (
        cq.Workplane("XY")
        .box(length, width, height, centered=(True, True, True))
    )

    # --- Fillet the edges along the length (edges parallel to X axis) ---
    # Edges parallel to the X axis (length direction) are those with |X direction
    result = box.edges("|X").fillet(fillet_radius)

    return result

final_result = create_cad()

cq.exporters.export(final_result, "experiments/claude_agnostic_skilled_sonnet_detailed/generation_20260222_232431/generated_models/00681463/gpt_generated.stl")