
import cadquery as cq

import sys, os
import math
import numpy as np
import cadquery as cq

def create_cad() -> cq.Workplane:
    # Parameters
    length = 0.9
    width = 1.5
    height = 0.75
    hole_diameter = 0.45
    hole_offset_x = -0.075  # offset towards the left (negative X direction)

    # Create the rectangular box
    result = (
        cq.Workplane("XY")
        .rect(length, width)
        .extrude(height)
    )

    # Add a circular hole offset slightly to the left from center
    result = (
        result
        .faces(">Z")
        .workplane()
        .center(hole_offset_x, 0)
        .hole(hole_diameter)
    )

    return result

final_result = create_cad()

cq.exporters.export(final_result, "experiments/claude_agnostic_skilled_sonnet_detailed/generation_20260222_232431/generated_models/00670231/gpt_generated.stl")