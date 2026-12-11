
import cadquery as cq

import sys, os
import math
import numpy as np
import cadquery as cq

def create_cad() -> cq.Workplane:
    # --- Parameters ---
    length = 0.1875
    width = 0.1875
    height = 0.75
    padding = 0.014063

    # Inner dimensions
    inner_length = length - 2 * padding
    inner_width = width - 2 * padding

    # --- Create the rectangular pipe ---
    # Start with the outer rectangle and extrude
    pipe = (
        cq.Workplane("XY")
        .rect(length, width)
        .extrude(height)
    )

    # Cut the inner rectangle to create the hollow pipe
    pipe = (
        pipe
        .faces(">Z")
        .workplane()
        .rect(inner_length, inner_width)
        .cutThruAll()
    )

    # Rotate 90 degrees around the X-axis
    pipe = pipe.rotate((0, 0, 0), (1, 0, 0), 90)

    final_result = pipe
    return final_result

final_result = create_cad()

cq.exporters.export(final_result, "experiments/claude_agnostic_skilled_sonnet_detailed/generation_20260222_232431/generated_models/00670256/gpt_generated.stl")