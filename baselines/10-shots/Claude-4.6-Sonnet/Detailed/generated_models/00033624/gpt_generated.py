
import cadquery as cq

import sys, os
import math
import numpy as np
import cadquery as cq

def create_cad() -> cq.Workplane:
    length = 0.21429
    width = 0.75
    height = 0.21429
    hole_diameter = 0.05371
    hole_radius = hole_diameter / 2
    padding = 0.048699

    # Create the base rectangular box
    result = (
        cq.Workplane("XY")
        .box(length, width, height)
    )

    # The box is centered at origin
    # Width runs along Y axis (0.75 units)
    # Holes are positioned along the length of the rectangle (Y axis)
    # padding from each end along Y axis
    hole_y1 = width / 2 - padding
    hole_y2 = -(width / 2 - padding)

    # Add cylindrical holes through the Z axis
    result = (
        result
        .faces(">Z").workplane()
        .pushPoints([(0, hole_y1), (0, hole_y2)])
        .hole(hole_diameter)
    )

    return result

final_result = create_cad()

cq.exporters.export(final_result, "experiments/claude_agnostic_kshot_sonnet_detailed/generation_20260222_232533/generated_models/00033624/gpt_generated.stl")