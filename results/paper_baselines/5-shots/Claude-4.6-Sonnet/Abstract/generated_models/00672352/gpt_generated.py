
import cadquery as cq

import sys, os
import math
import numpy as np
import cadquery as cq

def create_cad() -> cq.Workplane:
    # Dimensions
    length = 80.0   # X direction
    width  = 50.0   # Y direction
    height = 5.0    # extrusion height (marginal)

    hole_diameter = 6.0
    margin = 10.0   # distance from edges to hole centre

    # Create the rectangular base plate
    result = (
        cq.Workplane("XY")
        .rect(length, width)
        .extrude(height)
    )

    # Add a small circular hole in the top-right corner on the top face
    # The rectangle is centred at the origin, so the top-right corner is at
    # (+length/2, +width/2).  We offset inward by `margin` to place the hole.
    hole_x =  length / 2 - margin   #  +30
    hole_y =  width  / 2 - margin   #  +15

    result = (
        result
        .faces(">Z")          # select the top face
        .workplane()          # set workplane on that face
        .center(hole_x, hole_y)   # move origin to hole position
        .hole(hole_diameter)  # drill through the entire solid
    )

    return result

final_result = create_cad()

cq.exporters.export(final_result, "experiments/claude_agnostic_kshot_sonnet/generation_20260221_165625/generated_models/00672352/gpt_generated.stl")