
import cadquery as cq

import sys, os
import math
import numpy as np
import cadquery as cq

def create_cad() -> cq.Workplane:
    # Parameters
    length = 80.0      # overall length
    width  = 50.0      # overall width
    height = 10.0      # extrusion height
    fillet_radius = 8.0  # corner fillet radius

    # Create a rectangle with filleted corners using the Sketch API,
    # then extrude it into a solid.
    final_result = (
        cq.Workplane("XY")
        .sketch()
        .rect(length, width)          # draw the base rectangle
        .vertices()                   # select all four corner vertices
        .fillet(fillet_radius)        # apply fillet to each corner
        .finalize()                   # return to Workplane context
        .extrude(height)              # extrude the profile
    )

    return final_result

final_result = create_cad()

cq.exporters.export(final_result, "experiments/claude_agnostic_skilled_sonnet_abstract/generation_20260224_112729/generated_models/00681463/gpt_generated.stl")