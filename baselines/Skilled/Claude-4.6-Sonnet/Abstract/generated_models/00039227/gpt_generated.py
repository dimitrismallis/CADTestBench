
import cadquery as cq

import sys, os
import math
import numpy as np
import cadquery as cq

def create_cad() -> cq.Workplane:
    # Parameters
    cylinder_radius = 30
    cylinder_height = 20
    rect_width = 30
    rect_height = 10
    rect_depth = cylinder_height  # Cut all the way through

    # Create the cylinder
    cylinder = cq.Workplane("XY").cylinder(cylinder_height, cylinder_radius)

    # Cut a rectangular hole through the center of the cylinder
    result = (
        cylinder
        .faces(">Z")
        .workplane()
        .center(0, 0)
        .rect(rect_width, rect_height)
        .cutThruAll()
    )

    return result

final_result = create_cad()

cq.exporters.export(final_result, "experiments/claude_agnostic_skilled_sonnet_abstract/generation_20260224_112729/generated_models/00039227/gpt_generated.stl")