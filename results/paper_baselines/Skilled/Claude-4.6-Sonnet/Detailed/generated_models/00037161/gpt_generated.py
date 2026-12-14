
import cadquery as cq

import sys, os
import math
import numpy as np
import cadquery as cq

def create_cad() -> cq.Workplane:
    # Outer square dimensions
    outer_length = 1.5
    outer_width = 1.5
    height = 0.0255

    # Inner rectangle dimensions (to be cut out)
    inner_length = 0.12
    inner_width = 0.24

    # Create the outer square
    outer_square = cq.Workplane("XY").box(outer_length, outer_width, height)

    # Cut the inner rectangle from the center of the square (through the full height)
    final_result = (
        outer_square
        .faces(">Z")
        .workplane()
        .rect(inner_length, inner_width)
        .cutThruAll()
    )

    return final_result

final_result = create_cad()

cq.exporters.export(final_result, "experiments/claude_agnostic_skilled_sonnet_detailed/generation_20260222_232431/generated_models/00037161/gpt_generated.stl")