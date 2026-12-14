
import cadquery as cq

import sys, os
import math
import numpy as np
import cadquery as cq

def create_cad() -> cq.Workplane:
    # Dimensions
    length = 150  # mm
    width = 40    # mm
    height = 10   # mm
    hole_diameter = 8  # mm
    margin = 15   # mm from each end

    # Create the long rectangular plate
    result = (
        cq.Workplane("XY")
        .box(length, width, height)
    )

    # Add two holes near each end of the rectangle
    # Holes are positioned along the length axis, near both ends
    result = (
        result
        .faces(">Z").workplane()
        .pushPoints([
            (-(length / 2 - margin), 0),  # Near left end
            ( (length / 2 - margin), 0),  # Near right end
        ])
        .hole(hole_diameter)
    )

    return result

final_result = create_cad()

cq.exporters.export(final_result, "experiments/claude_agnostic_kshot_sonnet/generation_20260221_165625/generated_models/00033624/gpt_generated.stl")