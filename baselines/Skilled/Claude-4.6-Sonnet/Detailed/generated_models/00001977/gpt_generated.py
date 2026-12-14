
import cadquery as cq

import sys, os
import math
import numpy as np
import cadquery as cq

def create_cad() -> cq.Workplane:
    # Define the right triangle vertices
    # Right angle at origin, base along X, height along Y
    base = 0.20312
    height = 0.20312
    extrude_height = 0.75

    # Create the right triangle profile on the XY plane
    triangle = (
        cq.Workplane("XY")
        .moveTo(0, 0)
        .lineTo(base, 0)
        .lineTo(0, height)
        .close()
        .extrude(extrude_height)
    )

    # Rotate -90 degrees around the Y-axis
    result = triangle.rotate((0, 0, 0), (0, 1, 0), -90)

    return result

final_result = create_cad()

cq.exporters.export(final_result, "experiments/claude_agnostic_skilled_sonnet_detailed/generation_20260222_232431/generated_models/00001977/gpt_generated.stl")