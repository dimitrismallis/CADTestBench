
import cadquery as cq

import sys, os
import math
import numpy as np
import cadquery as cq

def create_cad() -> cq.Workplane:
    # --- Parameters ---
    length   = 0.75
    width    = 0.1875
    height   = 0.00391
    hole_dia = 0.12512

    # --- Model ---
    # Create the rectangular block centered at origin on XY plane
    result = (
        cq.Workplane("XY")
        .box(length, width, height)
        # Select the top face and create a workplane for the hole
        .faces(">Z")
        .workplane()
        # Drill a through-hole at the center (default origin = center of face)
        .hole(hole_dia)
    )

    return result

final_result = create_cad()

cq.exporters.export(final_result, "experiments/claude_agnostic_skilled_sonnet_detailed/generation_20260222_232431/generated_models/00000633/gpt_generated.stl")