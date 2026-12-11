
import cadquery as cq

import sys, os
import math
import numpy as np
import cadquery as cq

def create_cad() -> cq.Workplane:
    # Dimensions for the outer rectangle
    outer_width = 80
    outer_length = 60
    outer_height = 10  # Slight extrusion

    # Dimensions for the inner slot (roughly half the size)
    inner_width = 40
    inner_length = 30
    slot_depth = 6  # Less than outer_height to create a slot (not a through-hole)

    # Create the outer rectangular box
    result = (
        cq.Workplane("XY")
        .rect(outer_width, outer_length)
        .extrude(outer_height)
    )

    # Cut the inner rectangular slot from the top face
    result = (
        result
        .faces(">Z")          # Select the top face
        .workplane()           # Set workplane on top face
        .rect(inner_width, inner_length)
        .cutBlind(-slot_depth) # Negatively extrude (cut into the solid)
    )

    return result

final_result = create_cad()

cq.exporters.export(final_result, "experiments/claude_agnostic_kshot_sonnet/generation_20260221_165625/generated_models/00997580/gpt_generated.stl")