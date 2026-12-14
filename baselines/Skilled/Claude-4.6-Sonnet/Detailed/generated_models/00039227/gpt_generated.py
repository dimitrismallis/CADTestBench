
import cadquery as cq

import sys, os
import math
import numpy as np
import cadquery as cq

def create_cad() -> cq.Workplane:
    # Parameters
    diameter = 1.27949
    radius = diameter / 2

    rect_length = 0.787604
    rect_width = 0.506095

    # Cylinder height (arbitrary reasonable thickness)
    height = 0.2

    # Create the cylinder
    cylinder = cq.Workplane("XY").cylinder(height, radius)

    # Cut a rectangular slot through the center of the cylinder
    result = (
        cylinder
        .faces(">Z")
        .workplane()
        .rect(rect_length, rect_width)
        .cutThruAll()
    )

    return result

final_result = create_cad()

cq.exporters.export(final_result, "experiments/claude_agnostic_skilled_sonnet_detailed/generation_20260222_232431/generated_models/00039227/gpt_generated.stl")