
import cadquery as cq

import sys, os
import math
import numpy as np
import cadquery as cq

def create_cad() -> cq.Workplane:
    # Cylinder parameters
    diameter = 1.27949
    radius = diameter / 2
    height = 0.5  # Default height for the cylinder

    # Rectangle (slot) parameters
    rect_length = 0.787604
    rect_width = 0.506095

    # Create the cylinder
    cylinder = (
        cq.Workplane("XY")
        .circle(radius)
        .extrude(height)
    )

    # Cut a rectangular slot through the center of the cylinder
    result = (
        cylinder
        .faces(">Z").workplane()
        .rect(rect_length, rect_width)
        .cutThruAll()
    )

    return result

final_result = create_cad()

cq.exporters.export(final_result, "experiments/claude_agnostic_kshot_sonnet_detailed/generation_20260222_232533/generated_models/00039227/gpt_generated.stl")